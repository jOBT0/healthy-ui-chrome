import * as React from 'react'
import DashboardIcon from '@mui/icons-material/Dashboard'
import ExtensionIcon from '@mui/icons-material/Extension'
import { Outlet } from 'react-router'
import { ReactRouterAppProvider } from '@toolpad/core/react-router'
import type { Navigation, Authentication } from '@toolpad/core/AppProvider'
import SessionContext, { type Session } from 'SessionContext'

const NAVIGATION: Navigation = [
  {
    kind: 'header',
    title: 'Main'
  },
  {
    segment: 'overview',
    title: 'Overview',
    icon: <DashboardIcon />
  },
  {
    segment: 'example',
    title: 'Example Module',
    icon: <ExtensionIcon />
  }
]

const BRANDING = {
  title: 'Healthy UI'
}

const AUTHENTICATION: Authentication = {
  signIn: async () => {},
  signOut: async () => {}
}

export default function App() {
  const [session, setSession] = React.useState<Session | null>({
    user: {
      name: 'Healthy User',
      email: 'user@example.com'
    }
  })

  const sessionContextValue = React.useMemo(
    () => ({
      session,
      setSession,
      loading: false
    }),
    [session]
  )

  return (
    <ReactRouterAppProvider
      navigation={NAVIGATION}
      branding={BRANDING}
      session={session}
      authentication={AUTHENTICATION}
    >
      <SessionContext.Provider value={sessionContextValue}>
        <Outlet />
      </SessionContext.Provider>
    </ReactRouterAppProvider>
  )
}
