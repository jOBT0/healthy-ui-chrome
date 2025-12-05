// Detect YouTube navigation (including Shorts swipes) promptly while avoiding spam
const CHECK_INTERVAL_MS = 500
const HREF_CHECK_INTERVAL_MS = 200

let lastDispatchedUrl = null
let navigationObserverAttached = false
let hrefWatcherId = null
let hrefMutationObserver = null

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

    // Only mark as dispatched if the background script accepts the navigation.
    const markDispatched = () => {
      lastDispatchedUrl = canonical
    }
    const resetDispatched = () => {
      lastDispatchedUrl = null
    }

    const handleLastError = (error) => {
      if (!error) {
        markDispatched()
        return
      }
      if (
        error.message &&
        error.message.includes('Extension context invalidated')
      ) {
        resetDispatched()
        return
      }
      console.warn('Failed to notify background script', error)
      resetDispatched()
    }

    const maybePromise = chrome.runtime.sendMessage(message, (response) => {
      handleLastError(chrome.runtime.lastError)
      if (!response) {
        resetDispatched()
        return
      }
      if (response.logged === false) {
        // Only suppress retries for true duplicates; otherwise allow retry
        if (response.reason === 'duplicate' || response.reason === 'in-flight' || response.reason === 'recent') {
          markDispatched()
        } else {
          resetDispatched()
        }
        return
      }
      markDispatched()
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
  window.addEventListener('yt-navigate-start', () =>
    handleNavigationEvent('yt-navigate-start'),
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

  if (!hrefWatcherId) {
    // Shorts swipes often update location.href without firing SPA events; watch the URL directly
    let lastHref = window.location.href
    hrefWatcherId = setInterval(() => {
      if (window.location.href !== lastHref) {
        lastHref = window.location.href
        handleNavigationEvent('href-change')
      }
    }, HREF_CHECK_INTERVAL_MS)
  }

  if (!hrefMutationObserver && document?.body) {
    let lastHref = window.location.href
    hrefMutationObserver = new MutationObserver(() => {
      const current = window.location.href
      if (current !== lastHref) {
        lastHref = current
        handleNavigationEvent('mutation-observer')
      }
    })
    hrefMutationObserver.observe(document.body, { childList: true, subtree: true })
  }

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
