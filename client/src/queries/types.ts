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

// From Google Fact Check Tools API response shape

export interface FactCheckReview {
  languageCode: string
  publisher: {
    name: string
    site: string
  }
  textualRating: string
  title: string
  url: string
  reviewDate?: string
}

export interface FactCheckClaim {
  text: string
  claimant?: string
  claimDate?: string
  claimReview?: FactCheckReview[]
}

export interface FactCheckResponse {
  video_id: string
  title: string
  description_preview?: string
  claims: string[]
  // Key: original claim string sent by our backend
  fact_checks: Record<string, FactCheckClaim[]>
  transcript_used?: boolean
}
