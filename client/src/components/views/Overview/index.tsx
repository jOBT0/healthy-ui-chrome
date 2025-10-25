import Box from '@mui/material/Box'
import Item from 'components/ui/Item'
import Grid from '@mui/material/Grid'
import AccountView from 'components/views/Overview/components/AccountView'

const Overview = () => {
  return (
    <>
      <Box sx={{ flexGrow: 1, paddingBottom: '40px' }}>
        <Item>
          <Grid container spacing={3}>
            <Grid size={12}>
              <AccountView />
            </Grid>
          </Grid>
        </Item>
      </Box>

      <Box sx={{ flexGrow: 1, paddingBottom: '40px' }}>
        <Item>
          <Grid container spacing={3}>
            <Grid size={8}>Module 2</Grid>
            <Grid size={4}>Module 3</Grid>
          </Grid>
        </Item>
      </Box>
    </>
  )
}

export default Overview
