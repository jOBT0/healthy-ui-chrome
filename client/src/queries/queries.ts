import axios from 'axios'
import {
  AccountRespDTO,
  VideoCountResponse,
  VideoHistoryResponse,
  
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

export interface FactCheckResponse {
  video_id: string
  title: string
  description_preview?: string
  claims: string[]
  fact_checks: Record<string, Array<{
    text: string
    claimDate?: string
    claimant?: string
    claimReview: Array<{
      languageCode: string
      publisher: {
        name: string
        site: string
      }
      textualRating: string
      title: string
      url: string
      reviewDate?: string
    }>
  }>>
  transcript_used?: boolean
  message?: string
}

export async function fetchFactCheck(
  videoIdOrUrl: string
): Promise<FactCheckResponse> {
  const params = new URLSearchParams()
  if (videoIdOrUrl.startsWith('http')) {
    params.set('url', videoIdOrUrl)
  } else {
    params.set('video_id', videoIdOrUrl)
  }
  const { data } = await axios.get<FactCheckResponse>(
    `${api_path}/youtube/factcheck`,
    { params }
  )
  return data
}

export async function fetchVideoEvaluation(videoIdOrUrl: string): Promise<any> {
  const body = {
    video_id: videoIdOrUrl,
    // transcript will be fetched by backend if needed
  }
  
  const { data } = await axios.post(`${api_path}/evaluate_video`, body)
  return data
}
