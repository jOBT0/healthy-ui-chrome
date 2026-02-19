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
import type { FactCheckResponse } from 'queries/queries'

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
}

const ratingScores: Record<string, number> = {
  'True': 1,
  'Mostly True': 0.75,
  'Needs Context': 0.6,
  'Exaggerated': 0.5,
  'Unproven': 0.5,
  'Misleading': 0.25,
  'Mostly False': 0.1,
  'False': 0,
}

function computeVideoScore(factCheckData: any): number | null {
  const factChecksObj = factCheckData.fact_checks || {}

  const scores: number[] = []

  Object.values(factChecksObj).forEach((checks) => {
    if (!Array.isArray(checks)) return

    checks.forEach((check: any) => {
      const textualRating = check?.claimReview?.[0]?.textualRating
      if (!textualRating) return

      const score = ratingScores[textualRating] ?? 0.5
      scores.push(score)
    })
  })

  if (scores.length === 0) {
    return null
  }

  const total = scores.reduce((sum, s) => sum + s, 0)
  return total / scores.length // 0–1
}


export default function FactCheckView() {
  const [videoIdOrUrl, setVideoIdOrUrl] = useState<string | undefined>(undefined)
  const [loadingVideo, setLoadingVideo] = useState(true)

  // In extension mode we read cached data produced by the background worker.
  const [cachedData, setCachedData] = useState<FactCheckResponse | null>(null)
  const [cachedLoading, setCachedLoading] = useState(isExtensionBuild)

  let scoreLabel: string | null = null
  let scoreColor: 'success' | 'warning' | 'error' = null

  useEffect(() => {
    if (!isExtensionBuild) {
      setLoadingVideo(false)
      return
    }

    getCurrentYouTubeVideo().then((video) => {
      setVideoIdOrUrl(video || undefined)
      setLoadingVideo(false)
    })

    // Try to load cached fact-check data from the background worker.
    chrome.storage.local.get(
      ['factCheckData', 'factCheckVideoId', 'scoreLabel'],
      (stored) => {
        if (stored.factCheckData) {
          setCachedData(stored.factCheckData as FactCheckResponse)
        }
        setCachedLoading(false)
      }
    )

    // Listen for live updates from the background worker (e.g. if the
    // fact-check finishes while the popup is already open).
    const onStorageChange = (changes: { [key: string]: chrome.storage.StorageChange }, area: string) => {
      if (area === 'local' && changes.factCheckData?.newValue) {
        setCachedData(changes.factCheckData.newValue as FactCheckResponse)
      }
    }
    chrome.storage.onChanged.addListener(onStorageChange)
    return () => chrome.storage.onChanged.removeListener(onStorageChange)
  }, [])

  // In non-extension mode (dev server), fall back to calling the API directly.
  const {
    data: apiData,
    isLoading: apiLoading,
    error,
    refetch
  } = useFactCheck(isExtensionBuild ? undefined : videoIdOrUrl)

  // Use cached data in extension mode, API data otherwise.
  const factCheckData = isExtensionBuild ? cachedData : apiData
  const isLoading = isExtensionBuild ? cachedLoading : apiLoading

  if (loadingVideo) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    )
  }

  if (!isExtensionBuild && !videoIdOrUrl) {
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

  if (error && !isExtensionBuild) {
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
        {isExtensionBuild
          ? 'Navigate to a YouTube video — the fact-check will run automatically in the background.'
          : 'No fact-check data available.'}
      </Alert>
    )
  }

  const totalChecks = Object.values(factCheckData.fact_checks || {}).reduce<number>(
    (sum, checks) => sum + (Array.isArray(checks) ? checks.length : 0),
    0
  )

  if (totalChecks === 0) {
    // scoreLabel is managed by the background worker — no need to write it here.

    return (
      <Stack spacing={2}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              {factCheckData.title || 'Video Fact-Check'}
            </Typography>
            {factCheckData.description_preview && (
              <Typography variant="body2" color="text.secondary" paragraph>
                {factCheckData.description_preview}
              </Typography>
            )}
            <Alert severity="info" sx={{ mb: 2 }}>
              No fact-checks found in the database for this video's claims.
            </Alert>
            <Typography variant="body2" color="text.secondary">
              This doesn't mean the claims are true or false — it just means they haven't been formally fact-checked yet by major fact-checking organizations.
            </Typography>
          </CardContent>
        </Card>

        {factCheckData.claims && factCheckData.claims.length > 0 && (
          <Card>
            <CardContent>
              <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                🔍 Claims Searched ({factCheckData.claims.length})
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                These claims were extracted from the video and searched in the Google Fact Check database:
              </Typography>
              <Stack spacing={1}>
                {factCheckData.claims.map((claim, idx) => (
                  <Box
                    key={idx}
                    sx={{
                      p: 1.5,
                      bgcolor: 'action.hover',
                      borderRadius: 1,
                      borderLeft: '3px solid',
                      borderColor: 'grey.400'
                    }}
                  >
                    <Typography variant="body2">
                      <strong>{idx + 1}.</strong> "{claim.length > 150 ? claim.substring(0, 150) + '...' : claim}"
                    </Typography>
                    <Chip
                      label="No fact-check found"
                      size="small"
                      variant="outlined"
                      sx={{ mt: 1 }}
                    />
                  </Box>
                ))}
              </Stack>
            </CardContent>
          </Card>
        )}
      </Stack>
    )
  }

  const claimsWithChecks = Object.entries(factCheckData.fact_checks || {}).filter(
    ([_, checks]) => Array.isArray(checks) && checks.length > 0
  ) as [string, FactCheckResponse['fact_checks'][string]][]

  const videoScore = computeVideoScore(factCheckData) // 0–1 or null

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
  // scoreLabel is managed by the background worker — no need to write it here.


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
            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              Claim: "{claim.substring(0, 150)}{claim.length > 150 ? '...' : ''}"
            </Typography>
            <Stack spacing={2}>
              {checks.map((check, checkIndex) => {
                const review = check.claimReview?.[0]
                if (!review) return null

                const ratingColor = ratingColors[review.textualRating] || '#ff6b6b'

                return (
                  <Accordion key={checkIndex}>
                    <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                      <Box display="flex" alignItems="center" gap={1} width="100%">
                        <Chip
                          label={review.textualRating}
                          sx={{
                            backgroundColor: ratingColor,
                            color: 'white',
                            fontWeight: 'bold',
                          }}
                          size="small"
                        />
                        <Typography variant="body2" color="text.secondary">
                          {review.publisher.name}
                        </Typography>
                      </Box>
                    </AccordionSummary>
                    <AccordionDetails>
                      <Stack spacing={1}>
                        <Typography variant="body2">
                          <strong>Claim:</strong> "{check.text}"
                        </Typography>
                        {check.claimant && (
                          <Typography variant="body2" color="text.secondary">
                            <strong>Claimant:</strong> {check.claimant}
                          </Typography>
                        )}
                        {check.claimDate && (
                          <Typography variant="body2" color="text.secondary">
                            <strong>Date:</strong>{' '}
                            {new Date(check.claimDate).toLocaleDateString()}
                          </Typography>
                        )}
                        <Typography variant="body2">
                          <strong>Review:</strong> {review.title}
                        </Typography>
                        <Link
                          href={review.url}
                          target="_blank"
                          rel="noopener"
                          underline="hover"
                        >
                          Read full fact-check article →
                        </Link>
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

