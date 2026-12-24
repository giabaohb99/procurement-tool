import { Loader2 } from 'lucide-react'
import { useMemo } from 'react'

import { extractErrorMessage } from '@/core/api'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { FileDropzone } from '@/shared/ui/file-dropzone'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { useUnitImport } from '../hooks/use-unit-suggestions'
import type { UnitApplyItem, UnitImportStatus } from '../types/unit-suggestion'

const STATUS_LABEL: Record<UnitImportStatus, string> = {
  ready: 'Sẵn sàng',
  has_unit: 'Mã đã có đơn vị',
  not_found: 'Không tìm thấy mã',
  unit_unknown: 'Đơn vị chưa có trong danh mục, thêm ở màn Đơn vị trước',
  empty: 'Chưa điền đơn vị, bỏ qua',
}

const STATUS_TONE: Record<UnitImportStatus, string> = {
  ready: 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-400',
  has_unit: 'bg-muted text-muted-foreground',
  not_found: 'bg-destructive/10 text-destructive',
  unit_unknown: 'bg-amber-500/10 text-amber-700 dark:text-amber-400',
  empty: 'bg-muted text-muted-foreground',
}

interface UnitImportDialogProps {
  onClose: () => void
  /** Bấm *Ghi đơn vị*: trang ngoài mở hộp xác nhận rồi gọi ghi, như khi ghi từ bảng. */
  onApply: (items: UnitApplyItem[]) => void
}

/**
 * Nhập Excel (plan 261224 mục 3.6): máy chủ chỉ đọc hai cột Mã và Đơn vị chọn, trả bảng xem trước. Nhập xong CHƯA ghi gì; chỉ
 * dòng *Sẵn sàng* được gửi đi khi bấm *Ghi đơn vị*.
 */
export function UnitImportDialog({ onClose, onApply }: UnitImportDialogProps) {
  const reader = useUnitImport()
  const rows = reader.data?.rows
  const ready = useMemo<UnitApplyItem[]>(
    () =>
      (rows ?? []).flatMap((row) =>
        row.status === 'ready' && row.product_id !== null && row.unit_id !== null
          ? [{ product_id: row.product_id, unit_id: row.unit_id }]
          : [],
      ),
    [rows],
  )

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-4xl" closeLabel="Đóng">
        <DialogHeader>
          <DialogTitle>Nhập Excel đơn vị</DialogTitle>
          <DialogDescription>
            Máy chỉ đọc hai cột Mã và Đơn vị chọn. Nhập xong chưa ghi gì: xem bảng bên dưới rồi bấm Ghi đơn vị.
          </DialogDescription>
        </DialogHeader>
        <FileDropzone
          accept=".xlsx"
          hint="Kéo thả tệp Excel vào đây hoặc bấm để chọn tệp"
          onFiles={(files) => files[0] && reader.mutate(files[0])}
        />
        {reader.isPending && (
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Đang đọc tệp…
          </p>
        )}
        {reader.isError && (
          <p className="text-sm text-destructive" role="alert">
            {extractErrorMessage(reader.error)}
          </p>
        )}
        {rows && (
          <>
            <p className="text-sm">
              Đọc được {rows.length} dòng, {ready.length} dòng sẵn sàng ghi.
            </p>
            <div className="max-h-[45vh] overflow-auto rounded-md border">
              <Table aria-label="Kết quả đọc tệp">
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-16">Dòng</TableHead>
                    <TableHead>Mã</TableHead>
                    <TableHead>Tên</TableHead>
                    <TableHead>Đơn vị chọn</TableHead>
                    <TableHead>Trạng thái</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {rows.map((row) => (
                    <TableRow key={row.row_no}>
                      <TableCell className="tabular-nums">{row.row_no}</TableCell>
                      <TableCell className="whitespace-nowrap">{row.code}</TableCell>
                      <TableCell>{row.name || '—'}</TableCell>
                      <TableCell>{row.unit_text || '—'}</TableCell>
                      <TableCell>
                        <Badge className={STATUS_TONE[row.status]}>{STATUS_LABEL[row.status] ?? row.status}</Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </>
        )}
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>
            Đóng
          </Button>
          <Button type="button" disabled={ready.length === 0} onClick={() => onApply(ready)}>
            Ghi đơn vị ({ready.length} mã)
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
