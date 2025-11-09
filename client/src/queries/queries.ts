import axios from 'axios'
import {
  AccountRespDTO,
  VideoCountResponse,
  VideoHistoryResponse
} from 'queries/types'

const api_path = (() => {
  if (import.meta.env.MODE === 'extension') {
    return 'http://127.0.0.1:5000/api'
  }

  const base = import.meta.env.VITE_APP_API_PATH
  const port = import.meta.env.VITE_APP_API_PORT

  if (!base) {
    throw new Error('VITE_APP_API_PATH is not configured')
  }

  return port ? `${base}:${port}/api` : `${base}/api`
})()

/**
 *
 **/
export async function fetchAccountSnapshot(
  ibAccountId: string
): Promise<AccountRespDTO> {
  const endpoint_path = `/account/${ibAccountId}/snapshot`

  const { data } = await axios.get<AccountRespDTO>(
    `${api_path}${endpoint_path}`
  )
  return data
}

export async function fetchVideoCount(
  sessionId: string
): Promise<VideoCountResponse> {
  const { data } = await axios.get<VideoCountResponse>(
    `${api_path}/user/${sessionId}/video_count`
  )
  return data
}

export async function fetchVideoHistory(
  sessionId: string,
  limit = 50
): Promise<VideoHistoryResponse> {
  const params = new URLSearchParams()
  if (limit) {
    params.set('limit', String(limit))
  }
  const { data } = await axios.get<VideoHistoryResponse>(
    `${api_path}/video_log/${sessionId}`,
    { params }
  )
  return data
}
