# HealthU Chrome Extension

This folder packages the existing React control panel so it can be loaded as a Chrome extension popup.

## Build the popup bundle

Run the extension build from the `client/` project. It outputs the compiled assets into `extension/dist/`.

```sh
npm run build:extension
# or yarn build:extension
```

> The build uses Vite's `extension` mode (see `client/vite.config.ts`) to emit relative asset paths that work when served from the extension popup.

## Load the extension in Chrome

1. Open `chrome://extensions/` and toggle **Developer mode**.
2. Click **Load unpacked** and select this `extension/` directory.
3. Click the extension icon to open the popup; it renders the same control panel produced by the `client/` build.

> Need more room in the popup? The extension build runs with `import.meta.env.MODE === 'extension'`, so you can adjust the popup dimensions in `client/src/main.tsx` (see the injected `width`/`height` styles there) to fit your layout.

## Next steps

- Add real icons under `extension/icons/` and wire them up in `manifest.json`.
- Introduce background/service worker scripts or extension-specific permissions as new capabilities are required.
