import Button from '@mui/material/Button'
import Stack from '@mui/material/Stack'

const ExampleModule = () => {

  const handleLogCurrentUrl = () => {
    if (typeof chrome !== 'undefined' && chrome.tabs?.query) {
      chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        const [activeTab] = tabs
        if (activeTab?.url) {
          console.log('Active tab URL:', activeTab.url)
        } else {
          console.warn('Active tab URL unavailable')
        }
      })
    } else if (typeof window !== 'undefined') {
      console.log('Popup URL:', window.location.href)
    }
  }

  return (
    <Stack spacing={2}>
      <Button variant="outlined" onClick={handleLogCurrentUrl}>
        Log Active Tab URL
      </Button>
    </Stack>
  )
}
export default ExampleModule
