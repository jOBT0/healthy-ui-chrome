import { TableBody, TableCell, TableRow } from '@mui/material'

const TableRows = <T,>({ columns, data }: { columns: string[]; data: T[] }) => {
  const allRows = data.map((item, idx) => {
    const rows = columns.map((column, idy) => {
      const str = item[column]

      return <TableCell key={idy}>{str}</TableCell>
    })

    return <TableRow key={idx}>{rows}</TableRow>
  })

  return <TableBody>{allRows}</TableBody>
}

export default TableRows
