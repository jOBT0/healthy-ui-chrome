import React from 'react'
import Box from '@mui/material/Box'

const TreeButton = () => {
  const path = chrome.runtime.getURL("./assets/tree_button.png")
  return (
    <Box component="img" sx={{ wdith: 60, height: 60 }} src={path} alt="Tree Image" />
  )
}
export default TreeButton;
