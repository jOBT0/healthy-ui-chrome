# HealthU Chrome Extension

This folder packages the existing React control panel so it can be loaded as a Chrome extension popup.

## Build the popup bundle

Run the extension build from the `client/` project. It outputs the compiled assets into `extension/dist/`.

```sh
npm run build:extension
# or yarn build:extension
```

> The build uses Vite's `extension` mode (see `client/vite.config.ts`) to emit relative asset paths that work when served from the extension popup.

During the build the background service worker and content script are copied alongside the popup. On first run the background worker creates an alphanumeric session identifier, persists it to `chrome.storage.local`, checks for collisions, and registers it with the Flask backend via `POST /api/session`. Subsequent YouTube navigations trigger `POST /api/video_log` calls (only when the canonical video URL changes) and you can request the existing history through `GET /api/video_log/<session_id>`.

## Load the extension in Chrome

1. Open `chrome://extensions/` and toggle **Developer mode**.
2. Click **Load unpacked** and select this `extension/` directory.
3. Click the extension icon to open the popup; it renders the same control panel produced by the `client/` build.

> Need more room in the popup? The extension build runs with `import.meta.env.MODE === 'extension'`, so you can adjust the popup dimensions in `client/src/main.tsx` (see the injected `width`/`height` styles there) to fit your layout.

While the popup is open, the content script runs on `youtube.com` pages and listens for SPA events such as `yt-navigate-finish`, `popstate`, and `history.pushState` to keep track of the active video. Detected videos are sent to the background worker, which handles deduplication (using the last logged URL in `chrome.storage.local`) and communicates with the backend (`http://127.0.0.1:5000`) using the expected JSON payloads.

The popup now exposes two primary views:

- **Overview** &mdash; shows the active session identifier and a refreshable count of logged videos.
- **History** &mdash; lists recent YouTube URLs grouped by relative time (today, yesterday, earlier), again backed by the `/api/video_log/<session_id>` endpoint.

## Next steps

- Add real icons under `extension/icons/` and wire them up in `manifest.json`.
- Introduce background/service worker scripts or extension-specific permissions as new capabilities are required.
