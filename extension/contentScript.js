const CHECK_INTERVAL_MS = 2000
let lastDispatchedUrl = null
let navigationObserverAttached = false

// ------------------------------------------------------------
// ---------- VERIFY YOUTUBE URL ------------------------------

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
  dispatchVideoIfChanged(eventName);
  injectFlag();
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

// ------------------------------------------------------------
// ---------- FLAGGING UI -------------------------------------

function getVideoTitle() {
  return new Promise((resolve) => {
    const findTitle = () => {
      const titleNode = document.querySelector('#title h1 yt-formatted-string');
      titleNode ? resolve(titleNode) : requestAnimationFrame(findTitle);
      // TODO: implement timeout to prevent infinite loop?
    };
    findTitle();
  });
}

async function injectFlag() {
  chrome.storage.local.get(['scoreLabel'], async ({scoreLabel}) => {
    console.log('GOT scoreLabel: ' + scoreLabel)
    if (!scoreLabel) return; // No icon if no claims

    const titleElement = await getVideoTitle();
    if (titleElement.querySelector('.flag-icon')) return; // Avoid double injection

    const flagElement = document.createElement('span');
    flagElement.className = 'flag-icon';
    flagElement.style.marginLeft = '8px';
    flagElement.style.cursor = 'pointer';
    flagElement.textContent = 
      scoreLabel === 'Mostly reliable' ? '✅' : '🚩'; // TODO: change to mui/material icon

    titleElement.appendChild(flagElement);
  });
}

// ------------------------------------------------------------
// ---------- FUNCTION CALLS ----------------------------------

function initialize() {
  if (!isTopFrame()) {
    return
  }
  attachNavigationListeners()
  chrome.runtime.onMessage.addListener(handleRuntimeMessage)
  dispatchVideoIfChanged('initial')
  injectFlag()
}

initialize()
