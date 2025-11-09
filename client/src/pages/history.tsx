import * as React from 'react'
import { PageContainer } from '@toolpad/core/PageContainer'
import Stack from '@mui/material/Stack'

import HistoryView from 'components/views/History'

export default function HistoryPage() {
  return (
    <PageContainer slots={{ header: () => null }}>
      <Stack spacing={2}>
        <HistoryView />
      </Stack>
    </PageContainer>
  )
}
