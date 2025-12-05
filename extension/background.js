const BACKEND_BASE_URL = 'http://127.0.0.1:5000'
const SESSION_KEY = 'sessionId'
const LAST_LOGGED_KEY = 'lastLoggedUrl'
const RECENT_LOG_WINDOW_MS = 5000
const inFlightLogs = new Set()
const recentLogs = new Map()

async function ensureSessionId() {
  const stored = await chrome.storage.local.get(SESSION_KEY);
  if (stored[SESSION_KEY]) {
    return stored[SESSION_KEY];
  }

  const candidate = crypto.randomUUID().replace(/-/g, "");
  await chrome.storage.local.set({ [SESSION_KEY]: candidate });
  return candidate;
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

function canonicaliseYouTubeUrl(rawUrl) {
  try {
    const url = new URL(rawUrl)

    if (url.hostname.endsWith('youtu.be')) {
      const videoId = url.pathname.slice(1)
      if (!videoId) return null
      const canonical = new URL('https://www.youtube.com/watch')
      canonical.searchParams.set('v', videoId)
      return canonical.toString()
    }

    if (!url.hostname.includes('youtube.com')) return null

    if (url.pathname === '/watch') {
      const videoId = url.searchParams.get('v')
      if (!videoId) return null
      const canonical = new URL('https://www.youtube.com/watch')
      canonical.searchParams.set('v', videoId)
      const extraParams = ['list', 'index', 't', 'start']
      extraParams.forEach((param) => {
        const value = url.searchParams.get(param)
        if (value) canonical.searchParams.set(param, value)
      })
      return canonical.toString()
    }

    if (url.pathname.startsWith('/shorts/')) {
      const segments = url.pathname.split('/')
      const shortId = segments[2] || segments[segments.length - 1]
      if (!shortId) return null
      return `https://www.youtube.com/shorts/${shortId}`
    }

    return null
  } catch (_error) {
    return null
  }
}

async function logVideoView(canonicalUrl, timestamp) {
  console.log("[BG] logVideoView called", { canonicalUrl, timestamp });

  // Use try/finally to guarantee we clear in-flight state even on errors
  try {
    // Fast dedupe: skip if already in-flight or recently logged
    if (inFlightLogs.has(canonicalUrl)) {
      console.log('[BG] Skipping in-flight duplicate');
      return { logged: false, reason: 'in-flight' };
    }
    const lastTime = recentLogs.get(canonicalUrl);
    if (lastTime && Date.now() - lastTime < RECENT_LOG_WINDOW_MS) {
      console.log('[BG] Skipping recent duplicate');
      return { logged: false, reason: 'recent' };
    }

    const stored = await chrome.storage.local.get(LAST_LOGGED_KEY);
    const lastLogged = stored[LAST_LOGGED_KEY];
    if (lastLogged === canonicalUrl) {
      console.log("[BG] Skipping duplicate URL");
      return { logged: false, reason: "duplicate" };
    }

    inFlightLogs.add(canonicalUrl);

    const payload = { youtube_url: canonicalUrl };
    if (timestamp) {
      payload.timestamp = timestamp;
    }

    const response = await apiRequest("POST", "/api/video_log", payload);

    console.log("[BG] /api/video_log response", response.status);

    if (!response.ok) {
      const errorText = await response.text().catch(() => "");
      console.warn(
        "[BG] Video log failed:",
        response.status,
        errorText || "<no body>"
      );
      return { logged: false, status: response.status };
    }

    await chrome.storage.local.set({ [LAST_LOGGED_KEY]: canonicalUrl });
    recentLogs.set(canonicalUrl, Date.now());
    setTimeout(() => recentLogs.delete(canonicalUrl), RECENT_LOG_WINDOW_MS);

    try {
      // Notify any open extension views so they can refetch without polling
      chrome.runtime.sendMessage({ type: "VIDEO_LOGGED" });
    } catch (err) {
      console.warn("[BG] Failed to broadcast VIDEO_LOGGED", err);
    }
    return { logged: true };
  } finally {
    inFlightLogs.delete(canonicalUrl);
  }
}

chrome.runtime.onStartup.addListener(() => {
  ensureSessionId().catch((error) =>
    console.error('Failed to initialise session on startup', error)
  )
})

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  const { url } = changeInfo

  // If we see a URL change to a YouTube video, attempt logging immediately.
  if (url && isYouTubeUrl(url)) {
    const canonical = canonicaliseYouTubeUrl(url)
    if (canonical) {
      logVideoView(canonical).catch(() => {})
    }
  }

  // For completed loads, still ask the content script to double-check the page state.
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

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  console.log("[BG] onMessage", msg.type, msg);

  (async () => {
    try {
      switch (msg.type) {
        // ===== YouTube logging =====
        case "YOUTUBE_VIDEO_NAVIGATION": {
          const { url, timestamp } = msg.payload || {};
          console.log("[BG] YT navigation", url, timestamp);
          const result = await logVideoView(url, timestamp);
          sendResponse({ success: true, ...result });
          break;
        }

        case "REQUEST_SESSION_ID": {
          // Still return a session id for the UI, even though backend
          // no longer uses it.
          const stored = await chrome.storage.local.get(SESSION_KEY);
          let sessionId = stored[SESSION_KEY];
          if (!sessionId) {
            sessionId = crypto.randomUUID().replace(/-/g, "");
            await chrome.storage.local.set({ [SESSION_KEY]: sessionId });
          }
          sendResponse({ success: true, sessionId });
          break;
        }

        case "FETCH_HISTORY": {
          console.log("[BG] FETCH_HISTORY");
          const response = await apiRequest("GET", "/api/video_log");
          console.log("[BG] /api/video_log GET status", response.status);
          if (!response.ok) {
            const text = await response.text().catch(() => "");
            throw new Error(
              `History request failed: ${response.status} ${text}`
            );
          }
          const history = await response.json();
          sendResponse({ success: true, history });
          break;
        }

        // ===== Auth / generic API =====
        case "REGISTER": {
          const res = await fetch(`${BACKEND_BASE_URL}/api/auth/register`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: msg.email, password: msg.password }),
          });

          const data = await res.json().catch(() => ({}));
          if (res.ok) {
            await chrome.storage.local.set({
              logged_in: true,
              user_email: msg.email,
            });
          }
          sendResponse({ ok: res.ok, status: res.status, data });
          break;
        }

        case "LOGIN": {
          const result = await login(msg.email, msg.password);

          await chrome.storage.local.set({
            logged_in: true,
            user_email: result.email,
          });

          sendResponse({ ok: true, data: result });
          break;
        }

        case "LOGOUT": {
          await logout();
          sendResponse({ ok: true });
          break;
        }

        case "API_REQUEST": {
          const response = await apiRequest(msg.method, msg.endpoint, msg.body);
          const json = await response.json().catch(() => null);
          sendResponse({
            ok: response.ok,
            status: response.status,
            data: json,
          });
          break;
        }

        default: {
          console.log("[BG] Unknown message type", msg.type);
          sendResponse({ ok: false, error: "Unknown message type" });
        }
      }
    } catch (err) {
      console.error("[BG] Error handling message", msg.type, err);
      sendResponse({ ok: false, error: String(err?.message || err) });
    }
  })();

  // Important: keep this so async sendResponse works
  return true;
});

// Token helpers

async function getTokens() {
  return new Promise(resolve => {
    chrome.storage.local.get(["access_token", "refresh_token"], resolve);
  });
}

async function setTokens(access, refresh) {
  return new Promise(resolve => {
    chrome.storage.local.set(
      { access_token: access, refresh_token: refresh },
      resolve
    );
  });
}

async function clearTokens() {
  return new Promise(resolve => {
    chrome.storage.local.remove(["access_token", "refresh_token"], resolve);
  });
}

// Login

async function login(email, password) {
  const res = await fetch(`${BACKEND_BASE_URL}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.error || "Login failed");
  }

  const data = await res.json();
  await setTokens(data.access_token, data.refresh_token);

  await chrome.storage.local.set({
    logged_in: true,
    user_email: email,
  });

  return data;  // contains: access, refresh, user_id
}

// Refresh tokens

async function refreshTokens() {
  const { refresh_token } = await getTokens();

  if (!refresh_token) return null;

  const res = await fetch(`${BACKEND_BASE_URL}/api/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token })
  });

  if (!res.ok) {
    await clearTokens();
    return null;
  }

  const data = await res.json();
  await setTokens(data.access_token, refresh_token);

  return data.access_token;
}

// API request wrapper

async function apiRequest(method, endpoint, body = null) {
  let { access_token } = await getTokens();

  async function doRequest() {
    return fetch(`${BACKEND_BASE_URL}${endpoint}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        "Authorization": access_token ? `Bearer ${access_token}` : undefined,
      },
      body: body ? JSON.stringify(body) : null
    });
  }

  let res = await doRequest();

  // If 401 and we have a refresh token then attempt refresh
  if (res.status === 401) {
    access_token = await refreshTokens();
    if (!access_token) return res; // refresh failed then user logged out
    res = await doRequest();
  }

  return res;
}

// Logout

async function logout() {
  await clearTokens();

  await chrome.storage.local.remove(["logged_in", "user_email"]);
}
