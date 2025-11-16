import * as React from 'react'
import { PageContainer } from '@toolpad/core/PageContainer'
import FactCheckView from 'components/views/FactCheck'
import Stack from '@mui/material/Stack'

export default function FactCheckPage() {
  return (
    <PageContainer slots={{ header: () => null }}>
      <Stack spacing={2}>
        <FactCheckView />
      </Stack>
    </PageContainer>
  )
}


