import { useEffect, useState } from 'react'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'
import Button from '@mui/material/Button'
import CircularProgress from '@mui/material/CircularProgress'
import Link from '@mui/material/Link'

import { useVideoHistory } from 'queries/queriesHooks'
import useAsyncRender from 'hooks/useAsyncRender'
import { getStoredSessionId } from 'utils/extensionSession'
import { VideoLogEntry, VideoHistoryResponse } from 'queries/types'

const isExtensionBuild = import.meta.env.MODE === 'extension'

type HistorySection = {
  title: string
  entries: Array<{ entry: VideoLogEntry; relative: string; absolute: string }>
}

function formatSectionTitle(entryDate: Date, now: Date): string {
  const today = now.toDateString()
  const entryDay = entryDate.toDateString()

  if (entryDay === today) {
    return 'Today'
  }

  const yesterday = new Date(now)
  yesterday.setDate(now.getDate() - 1)

  if (entryDay === yesterday.toDateString()) {
    return 'Yesterday'
  }

  const formatter = new Intl.DateTimeFormat(undefined, {
    month: 'long',
    day: 'numeric',
    year: now.getFullYear() === entryDate.getFullYear() ? undefined : 'numeric'
  })

  return formatter.format(entryDate)
}

function formatRelativeTime(entryDate: Date, now: Date): string {
  const diffMs = now.getTime() - entryDate.getTime()
  const diffMinutes = Math.floor(diffMs / 60000)

  if (diffMinutes < 1) {
    return 'Just now'
  }
  if (diffMinutes < 60) {
    return `${diffMinutes} min${diffMinutes === 1 ? '' : 's'} ago`
  }

  const diffHours = Math.floor(diffMinutes / 60)
  if (diffHours < 24) {
    return `${diffHours} hr${diffHours === 1 ? '' : 's'} ago`
  }

  const diffDays = Math.floor(diffHours / 24)
  if (diffDays === 1) {
    return 'Yesterday'
  }
  if (diffDays < 7) {
    return `${diffDays} day${diffDays === 1 ? '' : 's'} ago`
  }

  const formatter = new Intl.DateTimeFormat(undefined, {
    month: 'short',
    day: 'numeric',
    year: now.getFullYear() === entryDate.getFullYear() ? undefined : 'numeric',
    hour: 'numeric',
    minute: '2-digit'
  })

  return formatter.format(entryDate)
}

function formatAbsoluteTime(entryDate: Date): string {
  const formatter = new Intl.DateTimeFormat(undefined, {
    hour: 'numeric',
    minute: '2-digit'
  })
  return formatter.format(entryDate)
}

function buildSections(entries: VideoLogEntry[]): HistorySection[] {
  const now = new Date()
  const map = new Map<string, HistorySection>()

  entries.forEach((entry) => {
    const entryDate = new Date(entry.timestamp)
    const sectionTitle = formatSectionTitle(entryDate, now)
    const relative = formatRelativeTime(entryDate, now)
    const absolute = formatAbsoluteTime(entryDate)

    if (!map.has(sectionTitle)) {
      map.set(sectionTitle, { title: sectionTitle, entries: [] })
    }

    map.get(sectionTitle)?.entries.push({ entry, relative, absolute })
  })

  return Array.from(map.values())
}

export default function HistoryView() {
  const [sessionId, setSessionId] = useState<string | undefined>(undefined)

  useEffect(() => {
    if (!isExtensionBuild) {
      return
    }

    let cancelled = false

    getStoredSessionId().then((resolved) => {
      if (!cancelled) {
        setSessionId(resolved)
      }
    })

    return () => {
      cancelled = true
    }
  }, [])

  const {
    data,
    isLoading,
    error,
    refetch,
    isFetching
  } = useVideoHistory(isExtensionBuild ? sessionId : undefined)

  if (!isExtensionBuild) {
    return (
      <Card variant="outlined">
        <CardContent>
          <Typography variant="body1">
            History is available when running as a Chrome extension.
          </Typography>
        </CardContent>
      </Card>
    )
  }

  if (sessionId === undefined) {
    return (
      <Card variant="outlined">
        <CardContent>
          <Typography variant="body1">Loading session information…</Typography>
        </CardContent>
      </Card>
    )
  }

  const historyData: VideoHistoryResponse =
    data ?? {
      session_id: sessionId,
      count: 0,
      youtube_urls: []
    }

  return useAsyncRender(
    isLoading,
    error,
    historyData,
    (history) => {
      const sections = buildSections(history.youtube_urls)

      return (
        <Card variant="outlined" sx={{ borderRadius: 3 }}>
          <CardContent>
            <Stack spacing={2}>
              <Stack direction="row" alignItems="center" spacing={2}>
                <Stack spacing={0.5}>
                  <Typography variant="h6">Viewing history</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Total videos tracked: {history.count}
                  </Typography>
                </Stack>
                <Button
                  variant="outlined"
                  size="small"
                  onClick={() => refetch()}
                  disabled={isFetching}
                  sx={{ ml: 'auto' }}
                >
                  {isFetching ? (
                    <>
                      <CircularProgress size={16} sx={{ mr: 1 }} />
                      Refreshing…
                    </>
                  ) : (
                    'Refresh'
                  )}
                </Button>
              </Stack>

              {sections.length === 0 ? (
                <Typography variant="body2" color="text.secondary">
                  No videos logged yet. Visit a YouTube video to start tracking.
                </Typography>
              ) : (
                <Stack spacing={3}>
                  {sections.map((section) => (
                    <Stack key={section.title} spacing={1.5}>
                      <Typography variant="subtitle2" color="text.secondary">
                        {section.title}
                      </Typography>
                      <Stack spacing={1}>
                        {section.entries.map(({ entry, relative, absolute }) => (
                          <Card key={entry.id} variant="outlined">
                            <CardContent sx={{ py: 1.5, px: 2 }}>
                              <Stack spacing={0.5}>
                                <Link
                                  href={entry.youtube_url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  underline="hover"
                                >
                                  {entry.youtube_url}
                                </Link>
                                <Typography variant="caption" color="text.secondary">
                                  {relative} • {absolute}
                                </Typography>
                              </Stack>
                            </CardContent>
                          </Card>
                        ))}
                      </Stack>
                    </Stack>
                  ))}
                </Stack>
              )}
            </Stack>
          </CardContent>
        </Card>
      )
    }
  )
}
