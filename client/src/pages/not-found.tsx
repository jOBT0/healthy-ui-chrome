import * as React from 'react'
import { PageContainer } from '@toolpad/core/PageContainer'
import Typography from '@mui/material/Typography'
import Stack from '@mui/material/Stack'
import Button from '@mui/material/Button'
import { useNavigate } from 'react-router'

export default function NotFoundPage() {
  const navigate = useNavigate()

  return (
    <PageContainer>
      <Stack spacing={2} alignItems="flex-start">
        <Typography variant="h4" fontWeight={700}>
          Page not found
        </Typography>
        <Typography variant="body1">
          The page you are looking for doesn&apos;t exist or has been moved.
        </Typography>
        <Button variant="contained" onClick={() => navigate('/overview')}>
          Go to Overview
        </Button>
      </Stack>
    </PageContainer>
  )
}
