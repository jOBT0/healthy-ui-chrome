import * as React from 'react'
import {
  AppBar,
  Toolbar,
  Typography,
  Popover,
  IconButton,
  Divider,
  useTheme
} from '@mui/material'
import Box from '@mui/material/Box'
import SettingsIcon from '@mui/icons-material/Settings'

const TopBar = () => {
  const [anchorEl, setAnchorEl] = React.useState<null | HTMLElement>(null)
  const open = Boolean(anchorEl)
  const id = open ? 'account-popover' : undefined

  const handleOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget)
  }
  const handleClose = () => setAnchorEl(null)
  const theme = useTheme()

  return (
    <AppBar position="fixed">
      <Toolbar>
        <Typography variant="h6">Left</Typography>

        <Box
          sx={{ ml: 'auto', display: 'flex', alignItems: 'center', gap: 1.5 }}
        >
          <IconButton aria-describedby={id} onClick={handleOpen} size="large">
            <SettingsIcon sx={{ color: theme.palette.primary.main }} />
          </IconButton>

          <Popover
            id={id}
            open={open}
            anchorEl={anchorEl}
            onClose={handleClose}
            anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
            transformOrigin={{ vertical: 'top', horizontal: 'right' }}
            PaperProps={{
              sx: {
                p: 2,
                minWidth: 280,
                borderRadius: 3,
                boxShadow: 3
              }
            }}
          >
            <Box>
              <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
                Account
              </Typography>
              <Divider sx={{ mb: 1 }} />
              <Box sx={{ display: 'grid', rowGap: 0.5 }}>
                <Typography variant="body2" sx={{ color: 'text.secondary' }}>
                  Account ID
                </Typography>
                <Typography variant="body1">my user id ?</Typography>

                <Typography
                  variant="body2"
                  sx={{ color: 'text.secondary', mt: 1 }}
                >
                  Username
                </Typography>
              </Box>
            </Box>
          </Popover>
        </Box>
      </Toolbar>
    </AppBar>
  )
}

export default TopBar
