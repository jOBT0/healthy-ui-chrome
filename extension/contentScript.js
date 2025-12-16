const CHECK_INTERVAL_MS = 2000
let lastDispatchedUrl = null
let navigationObserverAttached = false
let transcriptBuffer = new Set();

function readCaptionsFromDOM() {
  const nodes = document.querySelectorAll('.ytp-caption-segment');

  return Array.from(nodes)
    .map(n => n.textContent && n.textContent.trim())
    .filter(Boolean);
}

function collectTranscript() {
  if (!chrome.runtime?.id) return;
  const captions = readCaptionsFromDOM();
  const newLines = [];

  captions.forEach(line => {
    if (!transcriptBuffer.has(line)) {
      transcriptBuffer.add(line);
      newLines.push(line);
    }
  });

  if (newLines.length > 0) {
    chrome.runtime.sendMessage({
      type: 'TRANSCRIPT_UPDATE',
      lines: newLines
    });
  }
}

// Poll captions every second
setInterval(collectTranscript, 1000);

// Reset when video changes
let lastVideoId = null;

setInterval(() => {
  const id = new URLSearchParams(window.location.search).get('v');
  if (id && id !== lastVideoId) {
    lastVideoId = id;
    transcriptBuffer.clear();
    chrome.runtime.sendMessage({
      type: 'TRANSCRIPT_RESET',
      videoId: id
    });
  }
}, 2000);
function isTopFrame() {
  try {
    return window === window.top
  } catch (_error) {
    return false
  }
}

function canonicaliseYouTubeUrl(rawUrl) {
  try {
    const url = new URL(rawUrl, window.location.origin)
    if (url.hostname.endsWith('youtu.be')) {
      const videoId = url.pathname.slice(1)
      if (!videoId) {
        return null
      }
      const canonical = new URL('https://www.youtube.com/watch')
      canonical.searchParams.set('v', videoId)
      return canonical.toString()
    }

    if (!url.hostname.includes('youtube.com')) {
      return null
    }

    if (url.pathname === '/watch') {
      const videoId = url.searchParams.get('v')
      if (!videoId) {
        return null
      }
      const canonical = new URL('https://www.youtube.com/watch')
      canonical.searchParams.set('v', videoId)
      const extraParams = ['list', 'index', 't', 'start']
      extraParams.forEach((param) => {
        const value = url.searchParams.get(param)
        if (value) {
          canonical.searchParams.set(param, value)
        }
      })
      return canonical.toString()
    }

    if (url.pathname.startsWith('/shorts/')) {
      const segments = url.pathname.split('/')
      const shortId = segments[2] || segments[segments.length - 1]
      if (!shortId) {
        return null
      }
      return `https://www.youtube.com/shorts/${shortId}`
    }

    return null
  } catch (_error) {
    return null
  }
}

function dispatchVideoIfChanged(trigger) {
  try {
    const canonical = canonicaliseYouTubeUrl(window.location.href)
    if (!canonical || canonical === lastDispatchedUrl) {
      return
    }

    if (!chrome?.runtime?.id) {
      return
    }

    const message = {
      type: 'YOUTUBE_VIDEO_NAVIGATION',
      payload: {
        url: canonical,
        timestamp: new Date().toISOString(),
        trigger
      }
    }

    lastDispatchedUrl = canonical

    const handleLastError = (error) => {
      if (!error) {
        return
      }
      if (
        error.message &&
        error.message.includes('Extension context invalidated')
      ) {
        lastDispatchedUrl = null
        return
      }
      console.warn('Failed to notify background script', error)
    }

    const maybePromise = chrome.runtime.sendMessage(message, () => {
      handleLastError(chrome.runtime.lastError)
    })

    if (maybePromise && typeof maybePromise.catch === 'function') {
      maybePromise.catch((error) => {
        handleLastError(error)
      })
    }
  } catch (error) {
    if (error instanceof Error && error.message?.includes('Extension context invalidated')) {
      lastDispatchedUrl = null
      return
    }
    console.error('Failed to dispatch video navigation event', error)
  }
}

function handleNavigationEvent(eventName) {
  dispatchVideoIfChanged(eventName)
}

function instrumentHistoryMethod(method) {
  const original = history[method]
  history[method] = function instrumentedHistory(...args) {
    const result = original.apply(this, args)
    setTimeout(() => handleNavigationEvent(method), 0)
    return result
  }
}

function attachNavigationListeners() {
  if (navigationObserverAttached) {
    return
  }
  navigationObserverAttached = true

  instrumentHistoryMethod('pushState')
  instrumentHistoryMethod('replaceState')

  window.addEventListener('yt-navigate-finish', () =>
    handleNavigationEvent('yt-navigate-finish'),
    true
  )
  window.addEventListener('popstate', () =>
    handleNavigationEvent('popstate'),
    true
  )
  window.addEventListener('DOMContentLoaded', () =>
    handleNavigationEvent('DOMContentLoaded'),
    { once: true }
  )

  setInterval(() => dispatchVideoIfChanged('interval'), CHECK_INTERVAL_MS)
}

function handleRuntimeMessage(message) {
  if (message?.type === 'CHECK_CURRENT_VIDEO') {
    dispatchVideoIfChanged('tab-update')
  }
}

function initialise() {
  if (!isTopFrame()) {
    return
  }
  attachNavigationListeners()
  chrome.runtime.onMessage.addListener(handleRuntimeMessage)
  dispatchVideoIfChanged('initial')
}

initialise()

// // Bridge: page → content script (SAFE)
// window.addEventListener("message", (event) => {
//   if (event.source !== window) return;

//   // ✅ CRITICAL GUARD
//   if (!chrome.runtime?.id) return;

//   if (event.data?.type === "PAGE_GET_TRANSCRIPT") {
//     chrome.runtime.sendMessage(
//       { type: "GET_TRANSCRIPT" },
//       (res) => {
//         // guard again for safety
//         if (!chrome.runtime?.id) return;

//         window.postMessage(
//           { type: "PAGE_TRANSCRIPT_RESPONSE", payload: res },
//           "*"
//         );
//       }
//     );
//   }
// });
