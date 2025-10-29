export interface AccountSummary {
  userId?: string
  // Extend with additional account fields as backend shapes evolve
  [key: string]: unknown
}

export interface AccountRespDTO {
  account: AccountSummary
}
