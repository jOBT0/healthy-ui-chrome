import Box from '@mui/material/Box'

import { LeftMenu } from 'components/LeftMenu'
import { routes } from 'routes'
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  Outlet
} from 'react-router-dom'
import Overview from 'components/views/Overview'
import * as React from 'react'
import TopBar from 'components/Topbar'
import ExampleModule from 'components/views/ExampleModule'

const Layout = () => {
  return (
    <Box
      sx={{
        display: 'flex',
        minHeight: '100vh',
        backgroundColor: 'background.default'
      }}
    >
      <LeftMenu />
      <TopBar />

      <Box
        component="main"
        sx={{
          flexGrow: 1,
          pt: 2,
          px: 3,
          height: '100vh',
          overflow: 'auto',
          paddingTop: '120px'
        }}
      >
        <Outlet />
      </Box>
    </Box>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Overview />} />

          <Route path={routes.overview.slice(1)} element={<Overview />} />

          <Route path={routes.example.slice(1)} element={<ExampleModule />} />

          <Route path="*" element={<Navigate to={routes.overview} replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
