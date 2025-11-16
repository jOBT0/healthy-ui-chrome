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

  const claimsWithChecks = Object.entries(factCheckData.fact_checks || {}).filter(
    ([_, checks]) => Array.isArray(checks) && checks.length > 0
  )

  return (
    <Stack spacing={2}>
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
                            fontWeight: 'bold'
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
                            <strong>Date:</strong> {new Date(check.claimDate).toLocaleDateString()}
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

