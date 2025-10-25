import Box from '@mui/material/Box'
import Item from 'components/ui/Item'
import Grid from '@mui/material/Grid'
import RiskView from './components/RiskView'
import AccountView from './components/AccountView'
import PerformanceChartView from './components/PerformanceCharts'
import LiquidityView from './components/LiquidityView'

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
            <Grid size={8}>
              <RiskView />
            </Grid>
            <Grid size={4}>
              <LiquidityView />
            </Grid>
          </Grid>
        </Item>
      </Box>

      <PerformanceChartView />
    </>
  )
}

export default Overview
