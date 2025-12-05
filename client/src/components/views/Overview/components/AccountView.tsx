import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { isLoggedIn } from 'utils/extensionAuth'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'

import { useVideoCount } from 'queries/queriesHooks'
import useAsyncRender from 'hooks/useAsyncRender'

export default function AccountView() {
  const [loggedIn, setLoggedIn] = useState<boolean | null>(null)
  const queryClient = useQueryClient()

  useEffect(() => {
    isLoggedIn().then(setLoggedIn)
  }, [])

  useEffect(() => {
    const handler = (message: any) => {
      if (message?.type === 'VIDEO_LOGGED') {
        queryClient.invalidateQueries({ queryKey: ['video_count'] })
      }
    }
    chrome.runtime.onMessage.addListener(handler)
    return () => {
      chrome.runtime.onMessage.removeListener(handler)
    }
  }, [queryClient])

  const { data, isLoading, error } = useVideoCount({ enabled: loggedIn === true })

  if (loggedIn === null) return null

  if (loggedIn === false) {
    return (
      <Card variant="outlined">
        <CardContent>
          <Typography>Please sign in to view your overview.</Typography>
        </CardContent>
      </Card>
    )
  }

  const readyCount = data?.count ?? 0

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
            <Typography variant="h4" sx={{ mt: 2 }}>
              {readyCount}
            </Typography>
          <Typography variant="body2" color="text.secondary">
            Videos watched
          </Typography>
        </Stack>
      </CardContent>
    </Card>
    )
  )
}
