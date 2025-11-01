export interface AccountSummary {
  userId?: string
  // Extend with additional account fields as backend shapes evolve
  [key: string]: unknown
}

export interface AccountRespDTO {
  account: AccountSummary
}

export interface VideoCountResponse {
  session_id: string
  count: number
}

export interface VideoLogEntry {
  id: string
  youtube_url: string
  timestamp: string
}

export interface VideoHistoryResponse {
  session_id: string
  count: number
  youtube_urls: VideoLogEntry[]
}
