import * as React from 'react'
import * as ReactDOM from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router'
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
import ExamplePage from 'pages/example'
import NotFoundPage from 'pages/not-found'
import ErrorPage from 'pages/error'
import theme from './theme'

if (import.meta.env.MODE === 'extension') {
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
}

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false
    }
  }
})

const router = createBrowserRouter([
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
            Component: OverviewPage
          },
          {
            path: 'overview',
            Component: OverviewPage
          },
          {
            path: 'example',
            Component: ExamplePage
          },
          {
            path: '*',
            Component: NotFoundPage
          }
        ]
      }
    ]
  }
])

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
