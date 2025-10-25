import { useQuery } from '@tanstack/react-query'

import { fetchAccountSnapshot } from 'queries/queries'

const STALE_TIME = 60_000
const REFETCH_INTERVAL = 60_000

export function useAccountSnapshot(ibAccountId: string) {
  return useQuery({
    queryKey: ['account_snapshot', ibAccountId],
    queryFn: () => fetchAccountSnapshot(ibAccountId),
    staleTime: STALE_TIME,
    refetchInterval: REFETCH_INTERVAL
  })
}
