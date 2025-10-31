import * as React from 'react'
import { isRouteErrorResponse, useRouteError } from 'react-router'
import { PageContainer } from '@toolpad/core/PageContainer'
import Typography from '@mui/material/Typography'
import Stack from '@mui/material/Stack'
import Button from '@mui/material/Button'

export default function ErrorPage() {
  const error = useRouteError()

  const status = isRouteErrorResponse(error) ? error.status : undefined
  const message =
    (isRouteErrorResponse(error) && error.statusText) ||
    (error instanceof Error && error.message) ||
    'Something went wrong.'

  return (
    <PageContainer>
      <Stack spacing={2} alignItems="flex-start">
        <Typography variant="h3" fontWeight={700}>
          Oops!
        </Typography>
        <Typography variant="body1">
          {status ? `${status} – ${message}` : message}
        </Typography>
        <Button variant="contained" onClick={() => (window.location.href = '/')}>
          Back to dashboard
        </Button>
      </Stack>
    </PageContainer>
  )
}
