import * as React from 'react'
import LinearProgress from '@mui/material/LinearProgress'
import Stack from '@mui/material/Stack'
import { Outlet } from 'react-router'
import { DashboardLayout, ThemeSwitcher } from '@toolpad/core/DashboardLayout'
import { Account } from '@toolpad/core/Account'
import { useSession } from 'SessionContext'

function CustomActions() {
  return (
    <Stack direction="row" alignItems="center" spacing={1}>
      <ThemeSwitcher />
      <Account
        slotProps={{
          preview: {
            slotProps: { avatarIconButton: { sx: { border: 0 } } }
          }
        }}
      />
    </Stack>
  )
}

export default function Layout() {
  const { session, loading } = useSession()

  if (loading) {
    return (
      <div style={{ width: '100%' }}>
        <LinearProgress />
      </div>
    )
  }

  return (
    <DashboardLayout
      slots={{ toolbarActions: CustomActions }}
      branding={{ title: 'Healthy UI' }}
      sidebarExpandedWidth={200}
      sx={{ position: 'fixed', inset: 0, height: '100%', width: '100%', overflow: 'hidden' }}
    >
      <Outlet />
    </DashboardLayout>
  )
}
