const isExtensionBuild = import.meta.env.MODE === 'extension'

type ChromeWithStorage = typeof chrome & {
  storage?: {
    local: {
      get: (
        keys: string | string[] | Record<string, unknown> | null,
        callback: (items: Record<string, unknown>) => void
      ) => void
    }
  }
  runtime?: { lastError?: Error }
}

export async function getStoredSessionId(): Promise<string | undefined> {
  if (!isExtensionBuild || typeof chrome === 'undefined') {
    return undefined
  }

  return new Promise((resolve) => {
    const storage = (chrome as ChromeWithStorage).storage
    if (!storage?.local) {
      resolve(undefined)
      return
    }

    storage.local.get('sessionId', (items) => {
      const runtime = (chrome as ChromeWithStorage).runtime
      if (runtime?.lastError) {
        resolve(undefined)
        return
      }
      resolve(items?.sessionId as string | undefined)
    })
  })
}
