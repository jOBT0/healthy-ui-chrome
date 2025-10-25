import { TableCell, TableHead, TableRow } from '@mui/material'
import * as React from 'react'
import { Utility } from 'shared/utility'

const TableHeader = ({ columns }: { columns: string[] }) => {
  return (
    <TableHead>
      <TableRow>
        {columns.map((c) => (
          <TableCell key={c}>{Utility.underscoresToSpaces(c)}</TableCell>
        ))}
      </TableRow>
    </TableHead>
  )
}

export default TableHeader
