import { useState } from 'react'
import Box from '@mui/material/Box'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'
import TextField from '@mui/material/TextField'
import Button from '@mui/material/Button'
import Chip from '@mui/material/Chip'
import Link from '@mui/material/Link'
import Alert from '@mui/material/Alert'
import CircularProgress from '@mui/material/CircularProgress'
import Paper from '@mui/material/Paper'
import OpenInNewIcon from '@mui/icons-material/OpenInNew'
import BalanceIcon from '@mui/icons-material/Balance'
import WarningAmberIcon from '@mui/icons-material/WarningAmber'
import RecommendIcon from '@mui/icons-material/Recommend'
import PsychologyIcon from '@mui/icons-material/Psychology'
import SubtitlesIcon from '@mui/icons-material/Subtitles'
import LocalPhoneIcon from '@mui/icons-material/LocalPhone'
import SupportIcon from '@mui/icons-material/Support'

import { analyzeBias } from 'queries/queries'
import {
  BiasAnalysisResult,
  PoliticalLeaning,
  BiasIntensity,
  HelpfulResource
} from 'queries/types'

const isExtensionBuild = import.meta.env.MODE === 'extension'

// Color mappings for bias and intensity
const leaningColors: Record<PoliticalLeaning, 'info' | 'error' | 'default'> = {
  left: 'info',
  right: 'error',
  neutral: 'default'
}

const leaningLabels: Record<PoliticalLeaning, string> = {
  left: 'Left-leaning',
  right: 'Right-leaning',
  neutral: 'Neutral / Balanced'
}

const intensityColors: Record<BiasIntensity, 'success' | 'warning' | 'error'> = {
  mild: 'success',
  strong: 'warning',
  extreme: 'error'
}

const intensityLabels: Record<BiasIntensity, string> = {
  mild: 'Mild',
  strong: 'Strong',
  extreme: 'Extreme'
}

export default function BiasAnalyzerPage() {
  const [inputText, setInputText] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<BiasAnalysisResult | null>(null)

  const handleAnalyze = async () => {
    if (!inputText.trim()) {
      setError('Please enter some text to analyze.')
      return
    }

    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const analysisResult = await analyzeBias({ text: inputText })
      setResult(analysisResult)
    } catch (err: any) {
      if (err?.response?.status === 401) {
        setError('Could not analyze content. Please make sure you are logged in and try again.')
      } else if (err?.response?.status === 500) {
        setError('An error occurred on the server. Please try again later.')
      } else {
        setError(err?.message || 'Could not analyze content. Please try again.')
      }
    } finally {
      setIsLoading(false)
    }
  }

  const [isLoadingTranscript, setIsLoadingTranscript] = useState(false)

  const handleUseTranscript = async () => {
    if (!isExtensionBuild) return

    setIsLoadingTranscript(true)
    setError(null)

    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
      
      // Check if we're on a YouTube video page
      if (!tab?.url?.includes('youtube.com/watch')) {
        setError('Please navigate to a YouTube video page first.')
        setIsLoadingTranscript(false)
        return
      }

      if (tab?.id) {
        const results = await chrome.scripting.executeScript({
          target: { tabId: tab.id },
          func: async () => {
            // Helper to wait for element
            const waitForElement = (selector: string, timeout = 5000): Promise<Element | null> => {
              return new Promise((resolve) => {
                const element = document.querySelector(selector)
                if (element) {
                  resolve(element)
                  return
                }

                const observer = new MutationObserver(() => {
                  const el = document.querySelector(selector)
                  if (el) {
                    observer.disconnect()
                    resolve(el)
                  }
                })

                observer.observe(document.body, { childList: true, subtree: true })

                setTimeout(() => {
                  observer.disconnect()
                  resolve(null)
                }, timeout)
              })
            }

            // Helper to delay
            const delay = (ms: number) => new Promise(r => setTimeout(r, ms))

            try {
              // First, check if transcript panel is already open
              let transcriptSegments = document.querySelectorAll('ytd-transcript-segment-renderer')
              
              if (transcriptSegments.length === 0) {
                // Try to open transcript via the "...more" button in description
                const moreButton = document.querySelector('tp-yt-paper-button#expand') as HTMLElement
                if (moreButton) {
                  moreButton.click()
                  await delay(500)
                }

                // Look for "Show transcript" button
                const buttons = document.querySelectorAll('ytd-video-description-transcript-section-renderer button, button[aria-label*="transcript" i], ytd-button-renderer')
                let transcriptButton: HTMLElement | null = null
                
                for (const btn of buttons) {
                  const text = btn.textContent?.toLowerCase() || ''
                  const ariaLabel = btn.getAttribute('aria-label')?.toLowerCase() || ''
                  if (text.includes('show transcript') || text.includes('transcript') || ariaLabel.includes('transcript')) {
                    transcriptButton = btn as HTMLElement
                    break
                  }
                }

                // Alternative: Try the menu button approach
                if (!transcriptButton) {
                  // Click the "..." menu button below the video
                  const menuButton = document.querySelector('ytd-menu-renderer button[aria-label="More actions"], ytd-menu-renderer #button-shape button') as HTMLElement
                  if (menuButton) {
                    menuButton.click()
                    await delay(500)
                    
                    // Find "Show transcript" in the menu
                    const menuItems = document.querySelectorAll('ytd-menu-service-item-renderer, tp-yt-paper-item')
                    for (const item of menuItems) {
                      if (item.textContent?.toLowerCase().includes('transcript')) {
                        transcriptButton = item as HTMLElement
                        break
                      }
                    }
                  }
                }

                if (transcriptButton) {
                  transcriptButton.click()
                  await delay(1500) // Wait for transcript panel to load
                }
              }

              // Now try to get transcript segments
              await waitForElement('ytd-transcript-segment-renderer', 3000)
              transcriptSegments = document.querySelectorAll('ytd-transcript-segment-renderer')

              if (transcriptSegments.length === 0) {
                // Try alternative selector for transcript text
                const transcriptBody = document.querySelector('ytd-transcript-renderer, ytd-engagement-panel-section-list-renderer[target-id="engagement-panel-searchable-transcript"]')
                if (transcriptBody) {
                  const textElements = transcriptBody.querySelectorAll('yt-formatted-string, .segment-text, [class*="segment"]')
                  if (textElements.length > 0) {
                    const text = Array.from(textElements)
                      .map(el => el.textContent?.trim())
                      .filter(Boolean)
                      .join(' ')
                    return text.substring(0, 15000)
                  }
                }
                return { error: 'Could not find transcript. This video may not have captions available.' }
              }

              // Extract text from transcript segments
              const transcriptText = Array.from(transcriptSegments)
                .map(segment => {
                  const textEl = segment.querySelector('yt-formatted-string, .segment-text')
                  return textEl?.textContent?.trim() || ''
                })
                .filter(Boolean)
                .join(' ')

              if (!transcriptText) {
                return { error: 'Transcript appears to be empty.' }
              }

              return transcriptText.substring(0, 15000) // Limit to 15k chars

            } catch (err) {
              return { error: 'Failed to extract transcript: ' + String(err) }
            }
          }
        })

        const result = results?.[0]?.result
        
        if (typeof result === 'string') {
          setInputText(result)
        } else if (result?.error) {
          setError(result.error)
        } else {
          setError('Could not extract transcript from this video.')
        }
      }
    } catch (err) {
      setError('Could not access the YouTube page. Make sure you are on a YouTube video.')
    } finally {
      setIsLoadingTranscript(false)
    }
  }

  return (
    <Box sx={{ p: 2, maxWidth: 800, mx: 'auto' }}>
      <Stack spacing={3}>
        {/* Header */}
        <Box>
          <Typography variant="h5" fontWeight={600} gutterBottom>
            Bias & Sensitive-Content Analyzer
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ lineHeight: 1.7 }}>
            Detects political bias in content (left or right) and flags strong or extreme bias 
            with a brief explanation. Suggests a more moderate or opposite-leaning article to help 
            counterbalance the viewpoint. Identifies sensitive themes or delicate personal topics 
            such as depression or eating disorders to promote safe and responsible content consumption.
          </Typography>
        </Box>

        {/* Input Card */}
        <Card variant="outlined" sx={{ borderRadius: 3 }}>
          <CardContent>
            <Stack spacing={2}>
              <Typography variant="subtitle1" fontWeight={500}>
                Content to Analyze
              </Typography>
              
              <TextField
                multiline
                rows={6}
                fullWidth
                placeholder="Paste article text, claim, or click 'Use Transcript' to analyze the current YouTube video's transcript for bias and sensitive topics..."
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                variant="outlined"
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: 2
                  }
                }}
              />

              <Stack direction="row" spacing={2} alignItems="center" flexWrap="wrap" useFlexGap>
                <Button
                  variant="contained"
                  onClick={handleAnalyze}
                  disabled={isLoading || isLoadingTranscript || !inputText.trim()}
                  startIcon={isLoading ? <CircularProgress size={18} color="inherit" /> : <PsychologyIcon />}
                  sx={{ borderRadius: 2 }}
                >
                  {isLoading ? 'Analyzing...' : 'Analyze Content'}
                </Button>

                {isExtensionBuild && (
                  <Button
                    variant="outlined"
                    onClick={handleUseTranscript}
                    disabled={isLoading || isLoadingTranscript}
                    startIcon={isLoadingTranscript ? <CircularProgress size={18} color="inherit" /> : <SubtitlesIcon />}
                    sx={{ borderRadius: 2 }}
                  >
                    {isLoadingTranscript ? 'Loading Transcript...' : 'Use Transcript'}
                  </Button>
                )}
              </Stack>
            </Stack>
          </CardContent>
        </Card>

        {/* Error Alert */}
        {error && (
          <Alert severity="error" sx={{ borderRadius: 2 }}>
            {error}
          </Alert>
        )}

        {/* Results */}
        {result && (
          <Stack spacing={2}>
            <Typography variant="h6" fontWeight={500}>
              Analysis Results
            </Typography>

            {/* Political Bias Card */}
            <Card variant="outlined" sx={{ borderRadius: 3 }}>
              <CardContent>
                <Stack spacing={2}>
                  <Stack direction="row" alignItems="center" spacing={1}>
                    <BalanceIcon color="primary" />
                    <Typography variant="subtitle1" fontWeight={500}>
                      Political Bias
                    </Typography>
                  </Stack>

                  <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap">
                    <Chip
                      label={leaningLabels[result.politicalLeaning]}
                      color={leaningColors[result.politicalLeaning]}
                      variant="filled"
                      size="medium"
                    />
                    <Chip
                      label={`Intensity: ${intensityLabels[result.intensity]}`}
                      color={intensityColors[result.intensity]}
                      variant="outlined"
                      size="medium"
                    />
                  </Stack>

                  {result.explanation && (
                    <Paper
                      elevation={0}
                      sx={{
                        p: 2,
                        bgcolor: 'action.hover',
                        borderRadius: 2
                      }}
                    >
                      <Typography variant="body2" color="text.secondary">
                        {result.explanation}
                      </Typography>
                    </Paper>
                  )}
                </Stack>
              </CardContent>
            </Card>

            {/* Sensitive Topics Card */}
            <Card variant="outlined" sx={{ borderRadius: 3 }}>
              <CardContent>
                <Stack spacing={2}>
                  <Stack direction="row" alignItems="center" spacing={1}>
                    <WarningAmberIcon color="warning" />
                    <Typography variant="subtitle1" fontWeight={500}>
                      Sensitive Themes
                    </Typography>
                  </Stack>

                  {result.sensitiveTopics.length > 0 ? (
                    <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
                      {result.sensitiveTopics.map((topic, index) => (
                        <Chip
                          key={index}
                          label={topic}
                          color="warning"
                          variant="outlined"
                          size="small"
                        />
                      ))}
                    </Stack>
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      No sensitive themes detected in this content.
                    </Typography>
                  )}
                </Stack>
              </CardContent>
            </Card>

            {/* Helpful Resources Card - shown when sensitive topics are detected */}
            {result.helpfulResources && result.helpfulResources.length > 0 && (
              <Card 
                variant="outlined" 
                sx={{ 
                  borderRadius: 3,
                  borderColor: 'info.main',
                  bgcolor: 'info.dark',
                  backgroundImage: 'linear-gradient(135deg, rgba(33, 150, 243, 0.08) 0%, rgba(33, 150, 243, 0.02) 100%)'
                }}
              >
                <CardContent>
                  <Stack spacing={2}>
                    <Stack direction="row" alignItems="center" spacing={1}>
                      <SupportIcon color="info" />
                      <Typography variant="subtitle1" fontWeight={500}>
                        Helpful Resources & Support
                      </Typography>
                    </Stack>

                    <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                      Based on the sensitive topics detected, here are some resources that may be helpful:
                    </Typography>

                    <Stack spacing={2}>
                      {result.helpfulResources.map((resource: HelpfulResource, index: number) => (
                        <Paper
                          key={index}
                          elevation={0}
                          sx={{
                            p: 2,
                            bgcolor: 'background.paper',
                            borderRadius: 2,
                            border: '1px solid',
                            borderColor: 'divider'
                          }}
                        >
                          <Stack spacing={1}>
                            <Stack direction="row" alignItems="center" justifyContent="space-between" flexWrap="wrap" useFlexGap>
                              <Stack direction="row" alignItems="center" spacing={1}>
                                <Link
                                  href={resource.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  underline="hover"
                                  fontWeight={600}
                                  color="primary"
                                >
                                  {resource.title}
                                </Link>
                                <OpenInNewIcon fontSize="small" color="action" />
                              </Stack>
                              <Chip
                                label={resource.related_topic}
                                size="small"
                                variant="outlined"
                                color="warning"
                              />
                            </Stack>

                            {resource.description && (
                              <Typography variant="body2" color="text.secondary">
                                {resource.description}
                              </Typography>
                            )}

                            {resource.phone && (
                              <Stack direction="row" alignItems="center" spacing={0.5}>
                                <LocalPhoneIcon fontSize="small" color="success" />
                                <Typography variant="body2" fontWeight={500} color="success.main">
                                  {resource.phone}
                                </Typography>
                              </Stack>
                            )}
                          </Stack>
                        </Paper>
                      ))}
                    </Stack>
                  </Stack>
                </CardContent>
              </Card>
            )}

            {/* Suggestion Card */}
            <Card variant="outlined" sx={{ borderRadius: 3 }}>
              <CardContent>
                <Stack spacing={2}>
                  <Stack direction="row" alignItems="center" spacing={1}>
                    <RecommendIcon color="success" />
                    <Typography variant="subtitle1" fontWeight={500}>
                      Counterbalancing Suggestion
                    </Typography>
                  </Stack>

                  {result.suggestion ? (
                    <Paper
                      elevation={0}
                      sx={{
                        p: 2,
                        bgcolor: 'action.hover',
                        borderRadius: 2
                      }}
                    >
                      <Stack spacing={1}>
                        <Stack direction="row" alignItems="center" spacing={1}>
                          <Link
                            href={result.suggestion.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            underline="hover"
                            fontWeight={500}
                          >
                            {result.suggestion.title}
                          </Link>
                          <OpenInNewIcon fontSize="small" color="action" />
                        </Stack>

                        {result.suggestion.description && (
                          <Typography variant="body2" color="text.secondary">
                            {result.suggestion.description}
                          </Typography>
                        )}

                        {result.suggestion.leaning && (
                          <Chip
                            label={leaningLabels[result.suggestion.leaning]}
                            color={leaningColors[result.suggestion.leaning]}
                            variant="outlined"
                            size="small"
                            sx={{ width: 'fit-content' }}
                          />
                        )}
                      </Stack>
                    </Paper>
                  ) : (
                    <Typography variant="body2" color="text.secondary">
                      No alternative suggestion available for this content.
                    </Typography>
                  )}
                </Stack>
              </CardContent>
            </Card>
          </Stack>
        )}
      </Stack>
    </Box>
  )
}

