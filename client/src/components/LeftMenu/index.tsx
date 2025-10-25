import * as React from 'react'
import {
  Box,
  Divider,
  Drawer,
  List,
  ListItemButton,
  ListItemText
} from '@mui/material'
import { routes } from 'routes'
import { NavLink } from 'react-router-dom'
/**
 * Left menu (permanent drawer on md+, temporary on small screens optional)
 */
const drawerWidth = 240

const navItems = [
  { label: 'Overview', to: routes.overview },
  { label: 'Example', to: routes.example }
]

const SidebarNav = ({ linkStyle }: { linkStyle: any }) => {
  return (
    <List sx={{ width: 260 }}>
      {navItems.map(({ label, to }) => (
        <ListItemButton key={to} component={NavLink} to={to} sx={linkStyle}>
          <ListItemText primary={label} />
        </ListItemButton>
      ))}
    </List>
  )
}

const MenuItems = () => {
  const linkStyle = {
    color: '#ffffff',

    '&.active': {
      bgcolor: 'action.selected',
      fontWeight: 600,
      color: '#ffffff'
    }
  } as const

  return <SidebarNav linkStyle={linkStyle} />
}

export function LeftMenu() {
  return (
    <Drawer
      variant="permanent"
      sx={{
        width: drawerWidth,
        flexShrink: 0,
        [`& .MuiDrawer-paper`]: {
          backgroundColor: (theme) => theme.palette.primary.dark,
          width: drawerWidth,
          boxSizing: 'border-box',
          position: 'fixed',
          height: '100vh',
          overflow: 'hidden'
        }
      }}
    >
      <Divider />

      <Box sx={{ px: 1 }}>
        <MenuItems />
      </Box>
    </Drawer>
  )
}
