import { useEffect, useState } from 'react'
import { isLoggedIn } from 'utils/extensionAuth'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Button from '@mui/material/Button'
import CircularProgress from '@mui/material/CircularProgress'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'

import { useVideoCount } from 'queries/queriesHooks'
import useAsyncRender from 'hooks/useAsyncRender'

export default function AccountView() {
  const [loggedIn, setLoggedIn] = useState<boolean | null>(null)

  useEffect(() => {
    isLoggedIn().then(setLoggedIn)
  }, [])

  const { data, isLoading, error, refetch, isFetching } = useVideoCount()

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
