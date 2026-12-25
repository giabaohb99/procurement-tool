import { Loader2, TriangleAlert } from 'lucide-react'
import type { ReactNode } from 'react'

import { extractErrorMessage } from '@/core/api'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatDate } from '@/shared/utils/format-date'
import { useUnitSuggestion } from '../hooks/use-unit-suggestions'
import type { UnitSuggestionRow } from '../types/unit-suggestion'
import { PURCHASE_SOURCE_LABEL, suggestionText } from '../utils/unit-suggestion-display'

/** Câu đếm lần mua từ ĐMH ngoài phạm vi xem; `other` = bảng trên đã có dòng. */
function hiddenText(count: number, other: boolean): string {
  return `${count.toLocaleString('vi-VN')} lần mua ${other ? 'khác ' : ''}ngoài phạm vi xem của bạn.`
}

interface UnitSuggestionDialogProps {
  onClose: () => void
  /** Dòng đã bấm: hiện ngay phần đầu hộp trong lúc chờ các lần mua. */
  row: UnitSuggestionRow
  /** Ô Đơn vị chọn của dòng, dùng chung với bảng ngoài. */
  pickCell: ReactNode
}

/**
 * Popup một mã (plan 261224 mục 3.3): đủ mọi cột của bảng ngoài, kèm 20 lần mua gần nhất. Số ĐMH và NCC trống khi thiếu quyền
 * xem ĐMH (máy chủ đã lọc), nên ô trống ghi gạch.
 */
export function UnitSuggestionDialog({ onClose, row, pickCell }: UnitSuggestionDialogProps) {
  const { data, isLoading, isError, error } = useUnitSuggestion(row.product_id)
  const head = data ?? row

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-4xl" closeLabel="Đóng">
        <DialogHeader>
          <DialogTitle>{head.code}</DialogTitle>
          <DialogDescription>{head.name}</DialogDescription>
        </DialogHeader>
        <dl className="grid grid-cols-[8rem_1fr] gap-x-3 gap-y-1.5 text-sm">
          <dt className="text-muted-foreground">Phân loại hàng</dt>
          <dd>{head.item_group || '—'}</dd>
          {head.unit_text && (
            <>
              <dt className="text-muted-foreground">Chữ đang ghi</dt>
              <dd>{head.unit_text}, chưa khớp danh mục</dd>
            </>
          )}
          <dt className="text-muted-foreground">Đơn vị gợi ý</dt>
          <dd className="font-medium">{suggestionText(head)}</dd>
          <dt className="text-muted-foreground">Lý do</dt>
          <dd>{head.reason || '—'}</dd>
          {head.warnings.length > 0 && (
            <>
              <dt className="text-muted-foreground">Cảnh báo</dt>
              <dd className="space-y-0.5 text-amber-700 dark:text-amber-400">
                {head.warnings.map((warning) => (
                  <p key={warning} className="flex items-start gap-1">
                    <TriangleAlert className="mt-0.5 size-3.5 shrink-0" aria-hidden />
                    {warning}
                  </p>
                ))}
              </dd>
            </>
          )}
          {!head.is_active && (
            <>
              <dt className="text-muted-foreground">Trạng thái mã</dt>
              <dd>Ngưng dùng</dd>
            </>
          )}
          <dt className="text-muted-foreground self-center">Đơn vị chọn</dt>
          <dd className="max-w-60">{pickCell}</dd>
        </dl>

        <h3 className="mt-2 text-sm font-medium">Các lần mua gần nhất</h3>
        {isLoading ? (
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Đang tải các lần mua…
          </p>
        ) : isError ? (
          <p className="text-sm text-destructive" role="alert">
            {extractErrorMessage(error)}
          </p>
        ) : !data?.purchases.length ? (
          <p className="text-sm text-muted-foreground">
            {data?.hidden_purchases ? hiddenText(data.hidden_purchases, false) : 'Chưa mua lần nào trên hệ thống.'}
          </p>
        ) : (
          <div className="max-h-[50vh] overflow-auto rounded-md border">
            <Table aria-label={`Các lần mua ${head.code}`}>
              <TableHeader>
                <TableRow>
                  <TableHead>Nguồn</TableHead>
                  <TableHead>Số chứng từ</TableHead>
                  <TableHead>Ngày</TableHead>
                  <TableHead>Đơn vị</TableHead>
                  <TableHead className="text-right">Số lượng</TableHead>
                  <TableHead>Nhà cung cấp</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.purchases.map((line, index) => (
                  <TableRow key={`${line.source}-${line.doc_no ?? ''}-${index}`}>
                    <TableCell className="whitespace-nowrap">{PURCHASE_SOURCE_LABEL[line.source] ?? line.source}</TableCell>
                    <TableCell className="whitespace-nowrap">{line.doc_no || '—'}</TableCell>
                    <TableCell className="whitespace-nowrap">{line.date ? formatDate(line.date) : '—'}</TableCell>
                    <TableCell>{line.unit}</TableCell>
                    <TableCell className="text-right tabular-nums">
                      {line.qty === null ? '—' : line.qty.toLocaleString('vi-VN')}
                    </TableCell>
                    <TableCell>{line.supplier_name || '—'}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
        {data?.purchases.length && data.hidden_purchases ? (
          <p className="text-sm text-muted-foreground">{hiddenText(data.hidden_purchases, true)}</p>
        ) : null}
      </DialogContent>
    </Dialog>
  )
}
