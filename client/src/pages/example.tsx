import * as React from 'react'
import { PageContainer } from '@toolpad/core/PageContainer'
import ExampleModule from 'components/views/ExampleModule'
import Stack from '@mui/material/Stack'

export default function ExamplePage() {
  return (
    <PageContainer slots={{ header: () => null }}>
      <Stack spacing={2}>
        <ExampleModule />
      </Stack>
    </PageContainer>
  )
}
