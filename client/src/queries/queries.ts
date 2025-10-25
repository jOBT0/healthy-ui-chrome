import axios from 'axios'
import {
  AccountRespDTO,
} from 'queries/types'

const base = import.meta.env.VITE_APP_API_PATH
const port = import.meta.env.VITE_APP_API_PORT
const api_path = `${base}:${port}/api`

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

