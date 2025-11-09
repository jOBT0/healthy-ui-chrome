/// <reference types="vite/client" />

declare const chrome: {
  tabs?: {
    query(
      queryInfo: { active?: boolean; currentWindow?: boolean },
      callback: (tabs: Array<{ url?: string }>) => void
    ): void
  }
}
