import { Loader2 } from 'lucide-react'
import { Link } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { labelOf, STOCK_DOC_TYPE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatDate } from '@/shared/utils/format-date'
import { serialStatusTone } from '../config/serial-status'
import { useStockSerialHistory } from '../hooks/use-stock-serials'
import type { StockSerialRow } from '../types/stock-serial'
import { serialEntryNote, serialPlace, serialRoute } from '../utils/serial-display'

interface SerialHistoryDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  /** Dòng đã bấm ở màn tra: hiện ngay phần đầu hộp trong lúc chờ lịch sử. */
  serial: StockSerialRow
}

/**
 * Lịch sử một số seri (thiết kế 08 mục 3.6, hợp đồng seri mục 5): mọi phiếu đã xác nhận có seri này, mới nhất trước; ngày, phiếu,
 * kho đi, kho đến, đối tác, người lập. Phiếu hủy có dòng riêng. Sổ seri ghi theo phiếu có gõ seri, không phải ràng buộc.
 */
export function SerialHistoryDialog({ open, onOpenChange, serial }: SerialHistoryDialogProps) {
  const { can } = usePermission()
  const canOpenDoc = can('stock_doc', 'read')
  const { data, isLoading, isError, error } = useStockSerialHistory(serial.id)
  const head = data?.serial ?? serial
  const place = serialPlace(head)

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng" className="sm:max-w-4xl">
        <DialogHeader>
          <DialogTitle className="font-mono">{head.serial_no}</DialogTitle>
          <DialogDescription>
            {head.product_code} · {head.product_name}
            {head.lot_no ? ` · Lô ${head.lot_no}` : ''}
          </DialogDescription>
        </DialogHeader>
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <Badge className={serialStatusTone(head.status)}>{head.status_label}</Badge>
          {place && <span>{place}</span>}
          <span className="text-xs text-muted-foreground">Theo phiếu gần nhất có ghi seri.</span>
        </div>

        {isLoading ? (
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Đang tải lịch sử…
          </p>
        ) : isError ? (
          <p className="text-sm text-destructive" role="alert">
            {extractErrorMessage(error)}
          </p>
        ) : !data?.items.length ? (
          <p className="text-sm text-muted-foreground">Chưa có phiếu đã xác nhận nào ghi seri này.</p>
        ) : (
          <div className="max-h-[60vh] overflow-auto rounded-md border">
            <Table aria-label={`Lịch sử seri ${head.serial_no}`}>
              <TableHeader>
                <TableRow>
                  <TableHead>Ngày</TableHead>
                  <TableHead>Phiếu</TableHead>
                  <TableHead>Hàng đi</TableHead>
                  <TableHead>Đối tác</TableHead>
                  <TableHead>Người lập</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map((entry) => {
                  const note = serialEntryNote(entry)
                  return (
                    <TableRow key={`${entry.doc_id}-${entry.line_id}`}>
                      <TableCell className="whitespace-nowrap">{formatDate(entry.doc_date)}</TableCell>
                      <TableCell className="whitespace-nowrap">
                        {canOpenDoc && entry.in_scope !== false ? (
                          <Link className="text-primary hover:underline" to={appRoutes.inventory.stockDocDetail(entry.doc_id)}>
                            {entry.doc_code}
                          </Link>
                        ) : (
                          entry.doc_code
                        )}
                        <span className="block text-xs text-muted-foreground">
                          {labelOf(STOCK_DOC_TYPE, String(entry.doc_type))}
                          {note ? ` · ${note}` : ''}
                        </span>
                      </TableCell>
                      <TableCell>{serialRoute(entry)}</TableCell>
                      <TableCell>{entry.partner_name ?? ''}</TableCell>
                      <TableCell>{entry.created_by_name ?? ''}</TableCell>
                    </TableRow>
                  )
                })}
              </TableBody>
            </Table>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
