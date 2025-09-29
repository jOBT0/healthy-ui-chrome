import React from 'react';
import Box from '@mui/material/Box';
import Grid from '@mui/material/Grid';
import Typography from '@mui/material/Typography';

const Page1 = () => {
  const meterPath = chrome.runtime.getURL('./assets/meter.png');
  const treePath = chrome.runtime.getURL('./assets/tree_button.png');
  const bottlePath = chrome.runtime.getURL('./assets/bottle.png');

  return (
    <Box
      sx={{
        maxWidth: 320,
        height: 360,
        backgroundColor: '#ebf7e6',
        padding: 2,
        borderRadius: 2,
        boxShadow: 1,
        display: 'flex',
        flexDirection: 'column',
        gap: 2
      }}
    >
      {/* Header */}
      <Box
        sx={{
          height: '10%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: '#ebf7e6',
        }}
      >
        <Typography variant="h6" sx={{ color: '#097969', fontWeight: 'bold'}}>
          Carbon Tracker
        </Typography>
      </Box>

      {/* Emissions Info Card */}
      <Grid
        container
        alignItems="center"
        sx={{
          height: '40%',
          backgroundColor: 'white',
          borderRadius: 2,
          boxShadow: 2,
          padding: 1,
        }}
      >
        <Grid item xs={4} sx={{ display: 'flex', justifyContent: 'center' }}>
          <Box
            component="img"
            src={meterPath}
            alt="Meter"
            sx={{ height: 80, width: 80 }}
          />
        </Grid>
        <Grid item xs={8}>
          <Typography variant="body2" sx={{ color: '#333' }}>
            Today's Emissions: 10 kgCO₂
          </Typography>
        </Grid>
      </Grid>

      {/* Tree Impact */}
      <Grid
        container
        alignItems="center"
        sx={{
          height: '15%',
          backgroundColor: 'white',
          borderRadius: 2,
          boxShadow: 2,
          padding: 1,
        }}
      >
        <Grid item xs={3} sx={{ display: 'flex', justifyContent: 'center' }}>
          <Box
            component="img"
            src={treePath}
            alt="Tree"
            sx={{ height: 40, width: 40 }}
          />
        </Grid>
        <Grid item xs={9}>
          <Typography variant="body2" sx={{ color: '#333' }}>
            Plant 1 tree to offset
          </Typography>
        </Grid>
      </Grid>

      {/* Plastic Impact */}
      <Grid
        container
        alignItems="center"
        sx={{
          height: '15%',
          backgroundColor: 'white',
          borderRadius: 2,
          boxShadow: 2,
          padding: 1,
        }}
      >
        <Grid item xs={3} sx={{ display: 'flex', justifyContent: 'center' }}>
          <Box
            component="img"
            src={bottlePath}
            alt="Bottle"
            sx={{ height: 40, width: 40 }}
          />
        </Grid>
        <Grid item xs={9}>
          <Typography variant="body2" sx={{ color: '#333' }}>
            5 plastic bottles thrown
          </Typography>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Page1;