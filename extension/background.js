const BACKEND_BASE_URL = 'http://127.0.0.1:5000'
const SESSION_KEY = 'sessionId'
const LAST_LOGGED_KEY = 'lastLoggedUrl'
let fullTranscript = [];

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === 'TRANSCRIPT_RESET') {
    fullTranscript = [];
    return;
  }

  if (msg.type === 'TRANSCRIPT_UPDATE') {
    if (Array.isArray(msg.lines)) {
      fullTranscript.push(...msg.lines);
    }
    return;
  }

  if (msg.type === 'GET_TRANSCRIPT') {
    sendResponse({
      type: 'TRANSCRIPT_RESPONSE',
      transcript: fullTranscript.join(' ')
    });
    return true; // keep channel open
  }
});

async function ensureSessionId() {
  const stored = await chrome.storage.local.get(SESSION_KEY)
  if (stored[SESSION_KEY]) {
    return stored[SESSION_KEY]
  }

  for (let attempt = 0; attempt < 5; attempt += 1) {
    const candidate = crypto.randomUUID().replace(/-/g, '')
    const exists = await checkSessionExists(candidate)
    if (exists) {
      continue
    }

    const registered = await registerSession(candidate)
    if (registered) {
      await chrome.storage.local.set({ [SESSION_KEY]: candidate })
      return candidate
    }
  }

  throw new Error('Unable to create unique session identifier')
}

async function checkSessionExists(sessionId) {
  try {
    const response = await fetch(`${BACKEND_BASE_URL}/api/video_log/${sessionId}`)
    if (!response.ok) {
      return false
    }
    const data = await response.json()
    return Array.isArray(data.youtube_urls) && data.youtube_urls.length > 0
  } catch (error) {
    console.warn('Failed to verify session existence', error)
    return false
  }
}

async function registerSession(sessionId) {
  try {
    const response = await fetch(`${BACKEND_BASE_URL}/api/session`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId })
    })
    if (!response.ok) {
      const errorText = await response.text()
      console.error('Failed to register session', response.status, errorText)
      return false
    }
    return true
  } catch (error) {
    console.error('Failed to register session', error)
    return false
  }
}

function isYouTubeUrl(url) {
  try {
    const parsed = new URL(url)
    return (
      parsed.hostname.endsWith('youtube.com') ||
      parsed.hostname.endsWith('youtu.be')
    )
  } catch (_error) {
    return false
  }
}

async function logVideoView(canonicalUrl, timestamp) {
  const sessionId = await ensureSessionId()
  const stored = await chrome.storage.local.get(LAST_LOGGED_KEY)
  const lastLogged = stored[LAST_LOGGED_KEY]

  if (lastLogged === canonicalUrl) {
    return { logged: false, reason: 'duplicate' }
  }

  const payload = {
    session_id: sessionId,
    youtube_url: canonicalUrl
  }

  if (timestamp) {
    payload.timestamp = timestamp
  }

  const response = await fetch(`${BACKEND_BASE_URL}/api/video_log`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })

  if (!response.ok) {
    const errorText = await response.text()
    throw new Error(`Video log failed: ${response.status} ${errorText}`)
  }

  await chrome.storage.local.set({ [LAST_LOGGED_KEY]: canonicalUrl })
  return { logged: true }
}

chrome.runtime.onInstalled.addListener(() => {
  ensureSessionId().catch((error) =>
    console.error('Failed to initialise session on install', error)
  )
})

chrome.runtime.onStartup.addListener(() => {
  ensureSessionId().catch((error) =>
    console.error('Failed to initialise session on startup', error)
  )
})

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete' && tab?.url && isYouTubeUrl(tab.url)) {
    chrome.tabs
      .sendMessage(tabId, { type: 'CHECK_CURRENT_VIDEO' })
      .catch(() => {})
  }
})

chrome.tabs.onActivated.addListener(({ tabId }) => {
  chrome.tabs.get(tabId, (tab) => {
    if (chrome.runtime.lastError) {
      return
    }
    if (tab?.url && isYouTubeUrl(tab.url)) {
      chrome.tabs
        .sendMessage(tabId, { type: 'CHECK_CURRENT_VIDEO' })
        .catch(() => {})
    }
  })
})

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type === 'YOUTUBE_VIDEO_NAVIGATION') {
    ;(async () => {
      try {
        const result = await logVideoView(
          message.payload?.url,
          message.payload?.timestamp
        )
        sendResponse({ success: true, ...result })
      } catch (error) {
        console.error('Failed to log video view', error)
        sendResponse({ success: false, error: error.message })
      }
    })()
    return true
  }

  if (message?.type === 'REQUEST_SESSION_ID') {
    ;(async () => {
      try {
        const sessionId = await ensureSessionId()
        sendResponse({ success: true, sessionId })
      } catch (error) {
        sendResponse({ success: false, error: error.message })
      }
    })()
    return true
  }

  if (message?.type === 'FETCH_HISTORY') {
    ;(async () => {
      try {
        const sessionId = await ensureSessionId()
        const response = await fetch(
          `${BACKEND_BASE_URL}/api/video_log/${sessionId}`
        )
        if (!response.ok) {
          throw new Error(`History request failed: ${response.status}`)
        }
        const history = await response.json()
        sendResponse({ success: true, history })
      } catch (error) {
        console.error('Failed to fetch history', error)
        sendResponse({ success: false, error: error.message })
      }
    })()
    return true
  }

  return false
})
