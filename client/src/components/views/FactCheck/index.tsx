import { useEffect, useState } from 'react'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Typography from '@mui/material/Typography'
import Box from '@mui/material/Box'
import Chip from '@mui/material/Chip'
import Button from '@mui/material/Button'
import CircularProgress from '@mui/material/CircularProgress'
import Stack from '@mui/material/Stack'
import Accordion from '@mui/material/Accordion'
import AccordionSummary from '@mui/material/AccordionSummary'
import AccordionDetails from '@mui/material/AccordionDetails'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import Link from '@mui/material/Link'
import Alert from '@mui/material/Alert'
import { useFactCheck } from 'queries/queriesHooks'

const isExtensionBuild = import.meta.env.MODE === 'extension'

// Get current YouTube video from active tab
function getCurrentYouTubeVideo(): Promise<string | null> {
  if (!isExtensionBuild || !chrome?.tabs) {
    return Promise.resolve(null)
  }

  return new Promise((resolve) => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (!tabs || tabs.length === 0) {
        resolve(null)
        return
      }

      const tab = tabs[0]
      if (!tab?.url) {
        resolve(null)
        return
      }

      try {
        const url = new URL(tab.url)
        if (url.hostname.includes('youtube.com') || url.hostname === 'youtu.be') {
          if (url.pathname === '/watch') {
            const videoId = url.searchParams.get('v')
            resolve(videoId || tab.url)
            return
          }
          if (url.pathname.startsWith('/shorts/')) {
            resolve(url.pathname.split('/')[2] || tab.url)
            return
          }
          if (url.hostname === 'youtu.be') {
            resolve(url.pathname.slice(1) || tab.url)
            return
          }
          resolve(tab.url)
          return
        }
        resolve(null)
      } catch (error) {
        console.error('Failed to get current YouTube video', error)
        resolve(null)
      }
    })
  })
}

const ratingColors: Record<string, string> = {
  'False': '#ff6b6b',
  'True': '#51cf66',
  'Mostly False': '#ff8787',
  'Mostly True': '#69db7c',
  'Exaggerated': '#ffa94d',
  'Misleading': '#ffa94d',
  'Needs Context': '#ffd43b',
  'Unproven': '#adb5bd',
  'mixture': '#ffa726',
  'partly true': '#90caf9',
  'mostly true': '#69db7c',
  'true': '#51cf66',
}

const ratingScores: Record<string, number> = {
  'true': 1,
  'mostly true': 0.75,
  'partly true': 0.65,
  'mixture': 0.6,
  'needs context': 0.6,
  'exaggerated': 0.5,
  'unproven': 0.5,
  'misleading': 0.25,
  'mostly false': 0.1,
  'false': 0,
}

const normalizeRating = (textualRating?: string) =>
  (textualRating || 'Unproven').toLowerCase()


function computeVideoScore(factCheckData: any): number | null {
  const factChecksObj = factCheckData.fact_checks || {}
  const scores: number[] = []

  Object.values(factChecksObj).forEach((checks) => {
    if (!Array.isArray(checks)) return
    checks.forEach((check: any) => {
      const textualRating = normalizeRating(check?.claimReview?.[0]?.textualRating)
      if (!textualRating) return
      const score = ratingScores[textualRating] ?? 0.5
      scores.push(score)
    })
  })

  if (scores.length === 0) return null
  const total = scores.reduce((sum, s) => sum + s, 0)
  return total / scores.length
}


export default function FactCheckView() {
  const [videoIdOrUrl, setVideoIdOrUrl] = useState<string | undefined>(undefined)
  const [loadingVideo, setLoadingVideo] = useState(true)

  useEffect(() => {
    if (!isExtensionBuild) {
      setLoadingVideo(false)
      return
    }

    getCurrentYouTubeVideo().then((video) => {
      setVideoIdOrUrl(video || undefined)
      setLoadingVideo(false)
    })
  }, [])

  const {
    data: factCheckData,
    isLoading,
    error,
    refetch
  } = useFactCheck(videoIdOrUrl)

  if (loadingVideo) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    )
  }

  if (!videoIdOrUrl) {
    return (
      <Alert severity="info">
        Please navigate to a YouTube video page to see fact-check results.
      </Alert>
    )
  }

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <Stack spacing={2} alignItems="center">
          <CircularProgress />
          <Typography>Loading fact-checks...</Typography>
        </Stack>
      </Box>
    )
  }

  if (error) {
    return (
      <Alert severity="error" action={
        <Button size="small" onClick={() => refetch()}>
          Retry
        </Button>
      }>
        Failed to load fact-checks: {error instanceof Error ? error.message : 'Unknown error'}
      </Alert>
    )
  }

  if (!factCheckData) {
    return (
      <Alert severity="info">
        No fact-check data available.
      </Alert>
    )
  }

  const totalChecks = Object.values(factCheckData.fact_checks || {}).reduce(
    (sum, checks) => sum + (Array.isArray(checks) ? checks.length : 0),
    0
  )

  if (totalChecks === 0) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            {factCheckData.title || 'Video Fact-Check'}
          </Typography>
          <Alert severity="info">
            No fact-checks found for this video. The claims in this video may not have been fact-checked yet.
          </Alert>
        </CardContent>
      </Card>
    )
  }

  const claimsWithChecks = Object.entries(factCheckData.fact_checks || {})
  .filter(([_ , checks]) => Array.isArray(checks) && checks.length > 0)


  const videoScore = computeVideoScore(factCheckData) // 0–1 or null

  let scoreLabel = 'Unverified'
  let scoreColor: 'success' | 'warning' | 'error' = 'warning'

  if (videoScore !== null) {
    if (videoScore >= 0.7) {
      scoreLabel = 'Mostly reliable'
      scoreColor = 'success'
    } else if (videoScore <= 0.4) {
      scoreLabel = 'Potentially misleading'
      scoreColor = 'error'
    } else {
      scoreLabel = 'Mixed / uncertain'
      scoreColor = 'warning'
    }
  }


  return (
    <Stack spacing={2}>
      {videoScore !== null && (
        <Card>
          <CardContent>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Video reliability
            </Typography>
            <Box display="flex" justifyContent="space-between" alignItems="baseline">
              <Typography variant="h4" component="div">
                {Math.round(videoScore * 100)}%
              </Typography>
              <Chip label={scoreLabel} color={scoreColor} size="small" />
            </Box>
            <Box
              mt={2}
              sx={{
                width: '100%',
                height: 8,
                borderRadius: 999,
                backgroundColor: 'grey.800',
                overflow: 'hidden',
              }}
            >
              <Box
                sx={{
                  width: `${Math.round(videoScore * 100)}%`,
                  height: '100%',
                  borderRadius: 999,
                  backgroundColor:
                    scoreColor === 'success'
                      ? 'success.main'
                      : scoreColor === 'error'
                      ? 'error.main'
                      : 'warning.main',
                }}
              />
            </Box>
            <Typography variant="body2" color="text.secondary" mt={1.5}>
              Based on <strong>{totalChecks}</strong> fact-check
              {totalChecks === 1 ? '' : 's'} from verified sources.
            </Typography>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            {factCheckData.title}
          </Typography>
          {factCheckData.description_preview && (
            <Typography variant="body2" color="text.secondary" paragraph>
              {factCheckData.description_preview}
            </Typography>
          )}
          <Box display="flex" alignItems="center" gap={1} mb={2}>
            <Typography variant="body2" color="text.secondary">
              Fact-checks found:
            </Typography>
            <Chip label={totalChecks} color="primary" size="small" />
            {factCheckData.transcript_used && (
              <Chip label="Transcript used" size="small" />
            )}
          </Box>
        </CardContent>
      </Card>

      {claimsWithChecks.map(([claim, checks], claimIndex) => (
        <Card key={claimIndex}>
          <CardContent>
            <Box sx={{ mb: 1 }}>
              <Typography variant="subtitle1" fontWeight="bold">
                Claim: "{claim.substring(0, 150)}{claim.length > 150 ? '...' : ''}"
              </Typography>
            </Box>

            <Stack spacing={2}>
              {checks
                .filter((check: any) => check && typeof check === 'object' && Array.isArray(check.claimReview))
                .flatMap((check: any) =>
                  (check.claimReview ?? []).map((review: any) => ({ review, claimText: check.text }))
                )
                .map(({ review, claimText }: any, checkIndex: number) => {
                  const label = normalizeRating(review.textualRating)
                  const ratingColor = ratingColors[label] ?? '#9e9e9e'

                  return (
                    <Accordion key={checkIndex} sx={{ bgcolor: 'background.paper' }}>
                      <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                        <Box display="flex" alignItems="center" gap={1} width="100%" sx={{ overflow: 'hidden' }}>
                          {/* Rating badge */}
                          <Chip
                            label={review.textualRating || 'Unproven'}
                            sx={{
                              backgroundColor: ratingColor,
                              color: 'white',
                              fontWeight: 'bold',
                              flexShrink: 0,
                            }}
                            size="small"
                          />

                          {/* Publisher */}
                          <Typography 
                            variant="body2" 
                            color="text.secondary"
                            sx={{ 
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {review.publisher?.name || 'Unknown source'}
                          </Typography>
                        </Box>
                      </AccordionSummary>
                      <AccordionDetails>
                        <Stack spacing={1}>
                            <Typography variant="body2">
                              <strong>Claim:</strong> "{claimText || review.title || claim}"
                            </Typography>

                            {/* Optional claim date */}
                            {review.reviewDate && (
                              <Typography variant="body2" color="text.secondary">
                                <strong>Date:</strong> {new Date(review.reviewDate).toLocaleDateString()}
                              </Typography>
                            )}

                            {review.title && (
                            <Typography variant="body2">
                              <strong>Review Title:</strong> {review.title}
                            </Typography>
                            )}
                            
                            {review.url && (
                              <Link href={review.url} target="_blank" rel="noopener" underline="hover">
                                Read full fact-check article →
                              </Link>
                            )}

                          </Stack>
                      </AccordionDetails>
                    </Accordion>
                  )
              })}

            </Stack>
          </CardContent>
        </Card>
      ))}
    </Stack>
  )

}

