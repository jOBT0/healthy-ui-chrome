import * as React from 'react'
import DashboardIcon from '@mui/icons-material/Dashboard'
import HistoryIcon from '@mui/icons-material/History'
import BarChartIcon from '@mui/icons-material/BarChart'
import SettingsIcon from '@mui/icons-material/Settings'
import PolicyIcon from '@mui/icons-material/Policy'
import { Outlet } from 'react-router'
import { ReactRouterAppProvider } from '@toolpad/core/react-router'
import type { Navigation, Authentication } from '@toolpad/core/AppProvider'
import SessionContext, { type Session } from 'SessionContext'
import LoginDialog from './components/LoginDialog'

const NAVIGATION: Navigation = [
  { kind: 'header', title: 'Main' },
  { segment: 'overview', title: 'Overview', icon: <DashboardIcon /> },
  { segment: 'history', title: 'History', icon: <HistoryIcon /> },
  { segment: 'bias-analyzer', title: 'Bias Analyzer', icon: <PolicyIcon /> },
  { segment: 'stats', title: 'Statistics', icon: <BarChartIcon /> },
  { segment: 'settings', title: 'Settings', icon: <SettingsIcon /> },
]

const BRANDING = { title: 'Healthy UI' }

export default function App() {
  const [session, setSession] = React.useState<Session | null>(null)
  const [loginOpen, setLoginOpen] = React.useState(false)
  React.useEffect(() => {
    chrome.storage.local.get<{ logged_in?: boolean; user_email?: string }>(
      ["logged_in", "user_email"],
      (res) => {
        if (res.logged_in && res.user_email) {
          setSession({
            user: {
              name: res.user_email.split("@")[0],
              email: res.user_email,
            },
          })
        }
      })
    }, [])

  const AUTHENTICATION: Authentication = {
    signIn: async () => {
      setLoginOpen(true)

      return new Promise<void>((resolve, reject) => {
        const handleSuccess = (newSession: any) => {
          setSession(newSession)
          resolve()
        }

        const handleClose = () => reject(new Error("Login cancelled"))

        ;(window as any).__AUTH_HELPERS__ = { handleSuccess, handleClose }
      })
    },

    signOut: async () => {
      await chrome.runtime.sendMessage({ type: "LOGOUT" })
      setSession(null)
      window.close()
    },
  }

  const sessionContextValue = React.useMemo(
    () => ({ session, setSession, loading: false }),
    [session]
  )

  return (
    <>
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

      <LoginDialog
        open={loginOpen}
        onClose={() => {
          setLoginOpen(false)
          ;(window as any).__AUTH_HELPERS__?.handleClose()
        }}
        onSuccess={(newSession) => {
          chrome.storage.local.set({
            logged_in: true,
            user_email: newSession.user.email,
          })

          ;(window as any).__AUTH_HELPERS__?.handleSuccess(newSession)
          setLoginOpen(false)
        }}
      />
    </>
  )
}
