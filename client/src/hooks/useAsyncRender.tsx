import React from 'react'

export default function useAsyncRender<T>(
  isLoading: boolean,
  error: unknown,
  data: T | null | undefined,
  render: (data: T) => React.ReactNode
): React.ReactNode {
  if (isLoading) {
    return <div>Loading...</div>
  }

  if (error instanceof Error) {
    return <div>Error: {error.message}</div>
  }

  if (!data) {
    return null
  }

  return render(data)
}
