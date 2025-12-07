import { useQuery } from '@tanstack/react-query'

import {
  fetchAccountSnapshot,
  fetchVideoCount,
  fetchVideoHistory
} from 'queries/queries'

// Fetch fresh data on demand when notified; default polling disabled
const STALE_TIME = 0
const REFETCH_INTERVAL: false | number = false

export function useAccountSnapshot(ibAccountId: string | undefined) {
  return useQuery({
    queryKey: ['account_snapshot', ibAccountId],
    queryFn: () => {
      if (!ibAccountId) {
        throw new Error('Account ID is not configured')
      }
      return fetchAccountSnapshot(ibAccountId)
    },
    enabled: Boolean(ibAccountId),
    staleTime: STALE_TIME,
    refetchInterval: REFETCH_INTERVAL,
    refetchOnMount: 'always',
    refetchOnWindowFocus: true
  })
}

const VIDEO_COUNT_QUERY_KEY = 'video_count'
const VIDEO_HISTORY_QUERY_KEY = 'video_history'

export function useVideoCount(options?: { enabled?: boolean }) {
  const enabled = options?.enabled ?? true
  return useQuery({
    queryKey: ['video_count'],
    queryFn: () => fetchVideoCount(),
    staleTime: STALE_TIME,
    refetchInterval: REFETCH_INTERVAL,
    refetchOnMount: 'always',
    refetchOnWindowFocus: true,
    refetchIntervalInBackground: false,
    enabled
  });
}

export function useVideoHistory(limit = 50, options?: { enabled?: boolean }) {
  const enabled = options?.enabled ?? true
  return useQuery({
    queryKey: ['video_history', limit],
    queryFn: () => fetchVideoHistory(limit),
    staleTime: STALE_TIME,
    refetchInterval: REFETCH_INTERVAL,
    refetchOnMount: 'always',
    refetchOnWindowFocus: true,
    refetchIntervalInBackground: false,
    enabled
  });
}
