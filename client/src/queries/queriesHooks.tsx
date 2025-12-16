import { useQuery } from '@tanstack/react-query'

import {
  fetchAccountSnapshot,
  fetchVideoCount,
  fetchVideoHistory,
  fetchFactCheck,
  fetchVideoEvaluation
} from 'queries/queries'

const STALE_TIME = 60_000
const REFETCH_INTERVAL = 60_000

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
    refetchInterval: REFETCH_INTERVAL
  })
}

const VIDEO_COUNT_QUERY_KEY = 'video_count'
const VIDEO_HISTORY_QUERY_KEY = 'video_history'

export function useVideoCount(sessionId: string | undefined) {
  return useQuery({
    queryKey: [VIDEO_COUNT_QUERY_KEY, sessionId],
    queryFn: () => {
      if (!sessionId) {
        throw new Error('Session ID is not configured')
      }
      return fetchVideoCount(sessionId)
    },
    enabled: Boolean(sessionId),
    staleTime: STALE_TIME,
    refetchInterval: REFETCH_INTERVAL
  })
}

export function useVideoHistory(sessionId: string | undefined, limit = 50) {
  return useQuery({
    queryKey: [VIDEO_HISTORY_QUERY_KEY, sessionId, limit],
    queryFn: () => {
      if (!sessionId) {
        throw new Error('Session ID is not configured')
      }
      return fetchVideoHistory(sessionId, limit)
    },
    enabled: Boolean(sessionId),
    staleTime: STALE_TIME,
    refetchInterval: REFETCH_INTERVAL
  })
}

const FACT_CHECK_QUERY_KEY = 'fact_check'

export function useFactCheck(videoIdOrUrl: string | undefined) {
  return useQuery({
    queryKey: [FACT_CHECK_QUERY_KEY, videoIdOrUrl],
    queryFn: () => {
      if (!videoIdOrUrl) {
        throw new Error('Video ID or URL is required')
      }
      return fetchFactCheck(videoIdOrUrl)
    },
    enabled: Boolean(videoIdOrUrl),
    staleTime: STALE_TIME,
    refetchInterval: false // Don't auto-refetch fact-checks
  })
}

export const useVideoEvaluation = (videoIdOrUrl?: string) => {
  return useQuery({
    queryKey: ['videoEvaluation', videoIdOrUrl],
    queryFn: () => (videoIdOrUrl ? fetchVideoEvaluation(videoIdOrUrl) : Promise.reject('No video ID')),
    enabled: !!videoIdOrUrl,
    staleTime: 1000 * 60 * 5, // 5 minutes
  })
}
