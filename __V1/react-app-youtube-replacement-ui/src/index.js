import React from 'react'
import ReactDOM from 'react-dom/client'
import './index.css'
import App from './App'
import reportWebVitals from './reportWebVitals'
import { CacheProvider } from '@emotion/react'
import createCache from '@emotion/cache'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import {
  createTheme,
  StyledEngineProvider,
  ThemeProvider
} from '@mui/material/styles'
import { CssBaseline } from '@mui/material'
import StyleExamples from './components/examples/StyleExamples'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'

const cache = createCache({
  key: 'css',
  prepend: true
})

const queryClient = new QueryClient()

const rootElement = document.getElementById('root')
const root = ReactDOM.createRoot(document.getElementById('root'))

const theme = createTheme({
  components: {
    MuiPopover: {
      defaultProps: {
        container: rootElement
      }
    },
    MuiPopper: {
      defaultProps: {
        container: rootElement
      }
    }
  }
})

const router = createBrowserRouter([
  {
    path: '/components-examples',
    element: <StyleExamples />
  },
  {
    path: '/',
    element: <App />
  }
])

const popup = () => {
  return (
    <div>
      <div>this is the new popop but in react add</div>
    </div>
  )
}

console.log('we are in the popup')
root.render(
  <React.StrictMode>
    <StyledEngineProvider injectFirst>
      <CacheProvider value={cache}>
        <ThemeProvider theme={theme}>
          <QueryClientProvider client={queryClient}>
            <CssBaseline />
            <RouterProvider router={router} />
          </QueryClientProvider>
        </ThemeProvider>
      </CacheProvider>
    </StyledEngineProvider>
  </React.StrictMode>
)