import * as React from 'react'
import { PageContainer } from '@toolpad/core/PageContainer'
import OverviewView from 'components/views/Overview'
import Stack from '@mui/material/Stack'

export default function OverviewPage() {
  return (
    <PageContainer slots={{ header: () => null }}>
      <Stack spacing={2}>
        <OverviewView />
      </Stack>
    </PageContainer>
  )
}
