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

// Bias Analyzer Types
export type PoliticalLeaning = 'left' | 'right' | 'neutral'
export type BiasIntensity = 'mild' | 'strong' | 'extreme'

export interface BiasAnalysisSuggestion {
  title: string
  url: string
  description?: string
  leaning?: PoliticalLeaning
}

export interface HelpfulResource {
  title: string
  url: string
  description?: string
  phone?: string | null
  related_topic: string
}

export interface BiasAnalysisResult {
  politicalLeaning: PoliticalLeaning
  intensity: BiasIntensity
  explanation: string
  sensitiveTopics: string[]
  suggestion?: BiasAnalysisSuggestion
  helpfulResources?: HelpfulResource[] | null
}

export interface BiasAnalysisRequest {
  text: string
}
