const BACKEND_BASE_URL = 'http://127.0.0.1:5000'
const SESSION_KEY = 'sessionId'
const LAST_LOGGED_KEY = 'lastLoggedUrl'
const FACTCHECK_DATA_KEY = 'factCheckData'
const FACTCHECK_VIDEO_KEY = 'factCheckVideoId'
const SCORE_LABEL_KEY = 'scoreLabel'

// Mirror the rating-score map from FactCheckView so we can compute the
// reliability score without requiring the popup to be open.
const RATING_SCORES = {
  'True': 1,
  'Mostly True': 0.75,
  'Needs Context': 0.6,
  'Exaggerated': 0.5,
  'Unproven': 0.5,
  'Misleading': 0.25,
  'Mostly False': 0.1,
  'False': 0,
}

function computeVideoScore(factCheckData) {
  const factChecksObj = factCheckData.fact_checks || {}
  const scores = []

  Object.values(factChecksObj).forEach((checks) => {
    if (!Array.isArray(checks)) return
    checks.forEach((check) => {
      const textualRating = check?.claimReview?.[0]?.textualRating
      if (!textualRating) return
      const score = RATING_SCORES[textualRating] ?? 0.5
      scores.push(score)
    })
  })

  if (scores.length === 0) return null
  return scores.reduce((sum, s) => sum + s, 0) / scores.length
}

function deriveScoreLabel(videoScore) {
  if (videoScore === null) return null
  if (videoScore >= 0.7) return 'Mostly reliable'
  if (videoScore <= 0.4) return 'Potentially misleading'
  return 'Mixed / uncertain'
}

// Extract the 11-char video ID from a canonical YouTube URL.
function extractVideoId(canonicalUrl) {
  try {
    const url = new URL(canonicalUrl)
    if (url.pathname === '/watch') {
      return url.searchParams.get('v') || null
    }
    if (url.pathname.startsWith('/shorts/')) {
      return url.pathname.split('/')[2] || null
    }
    return null
  } catch (_err) {
    return null
  }
}

// Fire-and-forget: call the backend fact-check endpoint, compute the score,
// and cache everything in chrome.storage.local.
async function triggerFactCheck(canonicalUrl) {
  const videoId = extractVideoId(canonicalUrl)
  if (!videoId) return

  // Skip if we already computed for this exact video.
  const stored = await chrome.storage.local.get(FACTCHECK_VIDEO_KEY)
  if (stored[FACTCHECK_VIDEO_KEY] === videoId) return

  // Clear previous results so the flag resets while we compute.
  await chrome.storage.local.remove([FACTCHECK_DATA_KEY, SCORE_LABEL_KEY, FACTCHECK_VIDEO_KEY])

  try {
    const response = await fetch(
      `${BACKEND_BASE_URL}/api/youtube/factcheck?video_id=${encodeURIComponent(videoId)}`
    )
    if (!response.ok) {
      console.warn('Fact-check request failed', response.status)
      return
    }

    const factCheckData = await response.json()
    const videoScore = computeVideoScore(factCheckData)
    const scoreLabel = deriveScoreLabel(videoScore)

    await chrome.storage.local.set({
      [FACTCHECK_DATA_KEY]: factCheckData,
      [FACTCHECK_VIDEO_KEY]: videoId,
      [SCORE_LABEL_KEY]: scoreLabel,
    })
  } catch (error) {
    console.warn('Background fact-check failed', error)
  }
}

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
      .catch(() => { })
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
        .catch(() => { })
    }
  })
})

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type === 'YOUTUBE_VIDEO_NAVIGATION') {
    ; (async () => {
      try {
        const result = await logVideoView(
          message.payload?.url,
          message.payload?.timestamp
        )
        // Trigger fact-check in the background (fire-and-forget).
        // This runs independently so it does not block the response.
        triggerFactCheck(message.payload?.url).catch((err) =>
          console.warn('Background fact-check trigger failed', err)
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
    ; (async () => {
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
    ; (async () => {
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

  if (message?.type === 'REQUEST_FACTCHECK_DATA') {
    ; (async () => {
      try {
        const stored = await chrome.storage.local.get([
          FACTCHECK_DATA_KEY,
          FACTCHECK_VIDEO_KEY,
          SCORE_LABEL_KEY,
        ])
        sendResponse({
          success: true,
          factCheckData: stored[FACTCHECK_DATA_KEY] || null,
          factCheckVideoId: stored[FACTCHECK_VIDEO_KEY] || null,
          scoreLabel: stored[SCORE_LABEL_KEY] || null,
        })
      } catch (error) {
        sendResponse({ success: false, error: error.message })
      }
    })()
    return true
  }

  return false
})
