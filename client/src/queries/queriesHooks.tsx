import { useQuery } from '@tanstack/react-query'

import { fetchAccountSnapshot } from 'queries/queries'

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
