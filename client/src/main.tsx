import * as React from 'react'
import * as ReactDOM from 'react-dom/client'
import { createBrowserRouter, createHashRouter, Navigate, RouterProvider } from 'react-router'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { CssBaseline } from '@mui/material'
import { ThemeProvider } from '@mui/material/styles'
import '@fontsource/roboto/300.css'
import '@fontsource/roboto/400.css'
import '@fontsource/roboto/500.css'
import '@fontsource/roboto/700.css'
import App from './App'
import Layout from 'layouts/DashboardLayout'
import OverviewPage from 'pages/overview'
import HistoryPage from 'pages/history'
import FactCheckPage from 'pages/factcheck'
import BiasAnalyzerPage from 'pages/bias-analyzer'
import NotFoundPage from 'pages/not-found'
import ErrorPage from 'pages/error'
import theme from './theme'
import Stats from 'components/views/Stats'
import Settings from 'components/views/Settings'

const isExtensionBuild = import.meta.env.MODE === 'extension'

if (isExtensionBuild) {
  const width = '640px'
  const height = '720px'
  document.documentElement.style.width = width
  document.documentElement.style.height = height
  document.documentElement.style.background = '#fff'
  document.documentElement.style.overflow = 'hidden'
  document.body.style.margin = '0'
  document.body.style.width = width
  document.body.style.height = height
  document.body.style.background = '#fff'
  document.body.style.display = 'block'
  document.body.style.padding = '0'
  document.body.style.boxSizing = 'border-box'
  document.body.style.borderRadius = '0'
  document.body.style.overflow = 'hidden'
  const rootEl = document.getElementById('root')
  if (rootEl) {
    rootEl.style.width = '100%'
    rootEl.style.height = '100%'
  }

  if (window.location.pathname === '/index.html') {
    window.history.replaceState(null, '', '/')
  }
}

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false
    }
  }
})

const routes = [
  {
    Component: App,
    errorElement: <ErrorPage />,
    children: [
      {
        path: '/',
        Component: Layout,
        children: [
          {
            index: true,
            Component: () => <Navigate to="overview" replace />
          },
          {
            path: 'overview',
            Component: OverviewPage
          },
          {
            path: 'history',
            Component: HistoryPage
          },
          {
            path: 'stats',
            Component: Stats,
          },
          {
            path: 'settings',
            Component: Settings,
          },
          {
            path: 'factcheck',
            Component: FactCheckPage,
          },
          {
            path: 'bias-analyzer',
            Component: BiasAnalyzerPage,
          },
          {
            path: '*',
            Component: NotFoundPage
          }
        ]
      }
    ]
  }
]

const router = isExtensionBuild ? createHashRouter(routes) : createBrowserRouter(routes)

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <RouterProvider router={router} />
      </ThemeProvider>
    </QueryClientProvider>
  </React.StrictMode>
)
