import React from 'react'
import Box from '@mui/material/Box'
import Grid from '@mui/material/Grid'

const TopPanel = () => {
    return (
        <Box sx={{height:"15%", display:"flex", justifyContent: "center", borderRadius: '16px', background: 'white', boxShadow: 1}}> 
            <h1 style={{ color: '#097969' }}>Carbon Tracker</h1>
        </Box>   
    )
}
export default TopPanel;