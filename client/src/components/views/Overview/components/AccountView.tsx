import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography
} from '@mui/material'

import { useAccountSnapshot } from 'queries/queriesHooks'
import useAsyncRender from 'hooks/useAsyncRender'
import theme from 'theme'
import { AccountSummary } from 'queries/types'

const accountID = import.meta.env.VITE_ACCOUNT_ID
const isExtensionBuild = import.meta.env.MODE === 'extension'

const AccountTable = ({ data }: { data: AccountSummary }) => {
  const tableHead = (
    <TableHead>
      <TableRow>
        <TableCell>Video ID</TableCell>
        <TableCell>Another stat</TableCell>
      </TableRow>
    </TableHead>
  )

  const tableBody = (
    <TableBody>
      <TableRow>
        <TableCell>dynamic ID here</TableCell>
        <TableCell>another dynamic stat here</TableCell>
      </TableRow>
    </TableBody>
  )

  return (
    <>
      <Typography
        variant="h5"
        sx={{ paddingBottom: 2, color: theme.palette.text.primary }}
      >
        {data.userId}
      </Typography>
      <TableContainer>
        <Table>
          {tableHead}
          {tableBody}
        </Table>
      </TableContainer>
    </>
  )
}

export default function AccountView() {
  const shouldFetchSnapshot = Boolean(accountID) && !isExtensionBuild
  const { data, isLoading, error } = useAccountSnapshot(
    shouldFetchSnapshot ? accountID : undefined
  )

  const fallbackAccount: AccountSummary = {
    userId: 'user123'
  }

  return useAsyncRender(
    isLoading,
    error,
    data?.account ?? fallbackAccount,
    (account) => <AccountTable data={account} />
  )
}
