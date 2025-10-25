import { createTheme } from '@mui/material/styles'

const myTheme = createTheme({
  breakpoints: {
    values: {
      xs: 0,
      sm: 600,
      md: 900,
      lg: 1800,
      xl: 1600
    }
  },
  components: {
    MuiTableCell: {
      styleOverrides: {
        head: {
          textTransform: 'uppercase'
        }
      }
    },
    MuiToolbar: {
      styleOverrides: {
        root: {
          backgroundColor: 'white'
        }
      }
    },
    MuiContainer: {
      styleOverrides: {
        root: {
          marginBottom: '100px'
        }
      }
    }
  },
  palette: {
    primary: {
      light: '#FAFBFF',
      dark: '#1F1A34',
      main: '#4F5BD9'
    },
    text: {
      primary: '#000000'
    },
    action: {
      selected: 'rgba(255,255,255,0.08)'
    },
    background: {
      default: '#FAFBFF',
      paper: '#ffffff'
    }
  }
})

export default myTheme
