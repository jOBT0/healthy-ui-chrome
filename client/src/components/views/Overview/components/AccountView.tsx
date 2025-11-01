import { useEffect, useState } from 'react'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Button from '@mui/material/Button'
import CircularProgress from '@mui/material/CircularProgress'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'

import { useVideoCount } from 'queries/queriesHooks'
import useAsyncRender from 'hooks/useAsyncRender'
import { getStoredSessionId } from 'utils/extensionSession'

const isExtensionBuild = import.meta.env.MODE === 'extension'

export default function AccountView() {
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
  } = useVideoCount(isExtensionBuild ? sessionId : undefined)

  const readyCount = data?.count ?? 0
  const readySession = data?.session_id ?? sessionId ?? 'Unknown session'

  return useAsyncRender(
    isLoading,
    error,
    data,
    () => (
      <Card variant="outlined" sx={{ borderRadius: 3 }}>
        <CardContent>
          <Stack spacing={1}>
            <Typography variant="h6" color="text.secondary">
              Session
            </Typography>
            <Typography variant="subtitle1" sx={{ wordBreak: 'break-word' }}>
              {readySession}
            </Typography>
            <Typography variant="h4" sx={{ mt: 2 }}>
              {readyCount}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Videos watched
            </Typography>
            <Button
              variant="outlined"
              size="small"
              onClick={() => refetch()}
              disabled={isFetching}
              sx={{ alignSelf: 'flex-start', mt: 2 }}
            >
              {isFetching ? (
                <CircularProgress size={16} sx={{ mr: 1 }} />
              ) : (
                'Refresh'
              )}
            </Button>
          </Stack>
        </CardContent>
      </Card>
    )
  )
}
