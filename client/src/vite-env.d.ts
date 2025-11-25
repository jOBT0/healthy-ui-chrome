/// <reference types="vite/client" />
/// <reference types="chrome" />

declare const chrome: {
  tabs?: {
    query(
      queryInfo: { active?: boolean; currentWindow?: boolean },
      callback: (tabs: Array<{ url?: string }>) => void
    ): void
  }
}
