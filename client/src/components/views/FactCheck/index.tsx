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

const isExtensionBuild = import.meta.env.MODE === 'extension'

const ratingColors: Record<string, string> = {
  false: '#ef5350',
  'mostly false': '#ff8787',
  misleading: '#ffa726',
  exaggerated: '#ffa726',
  'needs context': '#ffd43b',
  mixture: '#ffd43b',
  unproven: '#adb5bd',
  'partly true': '#90caf9',
  'mostly true': '#69db7c',
  true: '#66bb6a',
}

const ratingScores: Record<string, number> = {
  true: 1,
  'mostly true': 0.75,
  'partly true': 0.65,
  mixture: 0.6,
  'needs context': 0.6,
  exaggerated: 0.5,
  unproven: 0.5,
  misleading: 0.25,
  'mostly false': 0.1,
  false: 0,
}

type Verdict = 'True' | 'False' | 'Unproven'

const verdictColors: Record<Verdict, string> = {
  True: '#51cf66',
  False: '#ff6b6b',
  Unproven: '#adb5bd',
}

function normalizeRating(textualRating?: string) {
  return (textualRating || 'Unproven').toLowerCase()
}

function computeClaimVerdict(checks: any[]): Verdict {
  const ratings = checks
    .flatMap((check) => check.claimReview || [])
    .map((review) => review.textualRating as string)

  const falseish = ['False', 'Mostly False', 'Misleading', 'Exaggerated']
  const trueish = ['True', 'Mostly True']

  if (ratings.some((r) => falseish.includes(r))) return 'False'
  if (ratings.some((r) => trueish.includes(r))) return 'True'
  return 'Unproven'
}

function computeVideoScore(factCheckData: any): number | null {
  const factChecksObj = factCheckData.fact_checks || {}
  const scores: number[] = []

  Object.values(factChecksObj).forEach((checksUnknown) => {
    const checks = checksUnknown as any[]
    if (!Array.isArray(checks)) return

    checks.forEach((check) => {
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

// --- Helpers to talk to background & get current video ---

function getTranscriptFromBackground(): Promise<string> {
  return new Promise((resolve) => {
    if (!isExtensionBuild || !(chrome as any)?.runtime?.id) {
      resolve('')
      return
    }

    ;(chrome as any).runtime.sendMessage(
      { type: 'GET_TRANSCRIPT' },
      (res: any) => {
        resolve(res?.transcript || '')
      }
    )
  })
}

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
            resolve(videoId || null)
            return
          }
          if (url.pathname.startsWith('/shorts/')) {
            resolve(url.pathname.split('/')[2] || null)
            return
          }
          if (url.hostname === 'youtu.be') {
            resolve(url.pathname.slice(1) || null)
            return
          }
        }
        resolve(null)
      } catch (error) {
        console.error('Failed to get current YouTube video', error)
        resolve(null)
      }
    })
  })
}

// --- Main component ---

export default function FactCheckView() {
  const [videoId, setVideoId] = useState<string | null>(null)
  const [initialising, setInitialising] = useState(true)

  const [factCheckData, setFactCheckData] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // 1) On mount, detect current video id
  useEffect(() => {
    ;(async () => {
      const id = await getCurrentYouTubeVideo()
      setVideoId(id)
      setInitialising(false)
    })()
  }, [])

  // 2) Whenever we have a video id, try to run the fact-check
  useEffect(() => {
    if (!videoId) return
    runFactCheck(videoId)
  }, [videoId])

  async function runFactCheck(id: string) {
    try {
      setError(null)
      setLoading(true)

      // 1. Get transcript from background (captions)
      const transcript = await getTranscriptFromBackground()

      // 2. If captions not ready yet
      if (!transcript || transcript.length < 200) {
        setFactCheckData({
          claims: [],
          fact_checks: {},
          transcript_used: false,
          error: 'Waiting for captions…',
        })
        setLoading(false)
        return
      }

      // 3. Call backend
      const response = await fetch('http://127.0.0.1:5000/api/youtube/factcheck', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          video_id: id,
          transcript,
        }),
      })

      if (!response.ok) {
        const text = await response.text()
        throw new Error(`Backend error ${response.status}: ${text}`)
      }

      const result = await response.json()
      setFactCheckData(result)
    } catch (err: any) {
      console.error('Failed to run fact-check', err)
      setError(err?.message || 'Failed to run fact-check.')
      setFactCheckData(null)
    } finally {
      setLoading(false)
    }
  }

  function handleRetry() {
    if (videoId) {
      runFactCheck(videoId)
    }
  }

  // ---------- RENDERING ----------

  if (initialising) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    )
  }

  if (!videoId) {
    return (
      <Alert severity="info">
        Please navigate to a YouTube video page to see fact-check results.
      </Alert>
    )
  }

  if (loading && !factCheckData) {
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
      <Alert
        severity="error"
        action={
          <Button size="small" onClick={handleRetry}>
            Retry
          </Button>
        }
      >
        {error}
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

  if (factCheckData.error === 'Waiting for captions…') {
    return (
      <Alert severity="info">
        Waiting for captions… Start the video with captions enabled; the fact-check will run
        automatically once enough transcript has been collected.
      </Alert>
    )
  }

  const factChecksObj = factCheckData.fact_checks || {}

  const totalChecks = Object.values(factChecksObj).reduce((sum: number, checksUnknown) => {
    const checks = checksUnknown as any[]
    return sum + (Array.isArray(checks) ? checks.length : 0)
  }, 0)

  if (totalChecks === 0) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            {factCheckData.title || 'Video Fact-Check'}
          </Typography>
          <Alert severity="info">
            No fact-checks found for this video. The claims in this video may not have been
            fact-checked yet.
          </Alert>
        </CardContent>
      </Card>
    )
  }

  const claimsWithChecks = Object.entries(factChecksObj).filter(
    ([_, checks]) => Array.isArray(checks) && (checks as any[]).length > 0
  )

  const videoScore = computeVideoScore(factCheckData)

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

      {claimsWithChecks.map(([claim, checksUnknown], claimIndex) => {
        const checks = checksUnknown as any[]
        const verdict = computeClaimVerdict(checks)

        return (
          <Card key={claimIndex}>
            <CardContent>
              <Box display="flex" alignItems="center" gap={1} mb={1}>
                <Chip
                  label={verdict}
                  sx={{
                    backgroundColor: verdictColors[verdict],
                    color: 'white',
                    fontWeight: 'bold',
                  }}
                  size="small"
                />
                <Typography variant="subtitle1" fontWeight="bold">
                  "{(claim as string).substring(0, 150)}
                  {(claim as string).length > 150 ? '...' : ''}"
                </Typography>
              </Box>

              <Stack spacing={2}>
                {checks.map((check: any, checkIndex: number) => {
                  const reviews = check.claimReview || []
                  if (!Array.isArray(reviews) || reviews.length === 0) {
                    return null
                  }

                  const primaryReview = reviews[0]
                  const ratingColor =
                    ratingColors[primaryReview.textualRating?.toLowerCase()] || '#ff6b6b'

                  return (
                    <Accordion key={checkIndex}>
                      <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                        <Box display="flex" alignItems="center" gap={1} width="100%">
                          <Chip
                            label={primaryReview.textualRating}
                            sx={{
                              backgroundColor: ratingColor,
                              color: 'white',
                              fontWeight: 'bold',
                            }}
                            size="small"
                          />
                          <Typography variant="body2" color="text.secondary">
                            {primaryReview.publisher?.name}
                          </Typography>
                        </Box>
                      </AccordionSummary>
                      <AccordionDetails>
                        <Stack spacing={1}>
                          <Typography variant="body2">
                            <strong>Claim:</strong> "{claim as string}"
                          </Typography>

                          {check.text && (
                            <Typography variant="body2" color="text.secondary">
                              <strong>Fact-check summary:</strong> {check.text}
                            </Typography>
                          )}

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

                          {reviews.map((review: any, reviewIndex: number) => (
                            <Box key={reviewIndex}>
                              <Typography variant="body2">
                                <strong>Review:</strong> {review.title}{' '}
                                ({review.textualRating})
                              </Typography>
                              <Link
                                href={review.url}
                                target="_blank"
                                rel="noopener"
                                underline="hover"
                              >
                                View fact-check source #{reviewIndex + 1} →
                              </Link>
                            </Box>
                          ))}
                        </Stack>
                      </AccordionDetails>
                    </Accordion>
                  )
                })}
              </Stack>
            </CardContent>
          </Card>
        )
      })}
    </Stack>
  )
}
