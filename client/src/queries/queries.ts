import axios from "axios";
import api from '../utils/axiosExtension';

import {
  AccountRespDTO,
  VideoCountResponse,
  VideoHistoryResponse,
  BiasAnalysisResult,
  BiasAnalysisRequest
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

export async function fetchVideoCount(): Promise<VideoCountResponse> {
  const { data } = await api.get(`/user/video_count`);
  return data;
}

export async function fetchVideoHistory(limit = 50): Promise<VideoHistoryResponse> {
  const params = { limit: String(limit) };
  const { data } = await api.get(`/video_log`, { params });
  return data;
}

/**
 * Analyze content for political bias and sensitive topics
 */
export async function analyzeBias(request: BiasAnalysisRequest): Promise<BiasAnalysisResult> {
  const { data } = await api.post<BiasAnalysisResult>(`/bias-analyzer`, request);
  return data;
}
