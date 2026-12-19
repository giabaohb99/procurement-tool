import { CircleAlert, Info, Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { labelOf, STOCK_REPORT_GROUP } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { useUpdateReasonBins } from '../hooks/use-stock-catalog'
import type { StockReason } from '../types/stock-doc'
import {
  BIN_OPTIONS,
  canHaveFromBin,
  canHaveToBin,
  fromBinLabel,
  reasonBinErrors,
  toBinLabel,
} from '../utils/stock-reason-bins'

const EMPTY = 'none'

interface StockReasonDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  reason: StockReason
  /** `warehouse.write`: mới sửa được hai ô ngăn. */
  canEdit: boolean
}

function yesNo(value: boolean | undefined): string {
  return value ? 'Có' : 'Không'
}

/**
 * Chi tiết một loại nhập xuất (luật D16: bấm dòng mở chi tiết, sửa trong chi tiết; popup dòng phải đủ cột). Chỉ hai ô ngăn sửa
 * được; tên, mã, loại phiếu và các cờ chỉ xem. Đổi ngăn chỉ áp cho lần lưu phiếu sau.
 */
export function StockReasonDialog({ open, onOpenChange, reason, canEdit }: StockReasonDialogProps) {
  const update = useUpdateReasonBins()
  const [from, setFrom] = useState<number | null>(reason.from_sub_kind ?? null)
  const [to, setTo] = useState<number | null>(reason.to_sub_kind ?? null)
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)
  const errors = reasonBinErrors(reason.doc_type, from, to)
  const locked = !!reason.bins_locked
  const fromEditable = canEdit && !locked && canHaveFromBin(reason.doc_type)
  const toEditable = canEdit && !locked && canHaveToBin(reason.doc_type)
  const changed = from !== (reason.from_sub_kind ?? null) || to !== (reason.to_sub_kind ?? null)

  const save = async () => {
    if (inFlight.current) return
    if (errors.length) {
      setShowErrors(true)
      return
    }
    inFlight.current = true
    try {
      await update.mutateAsync({ id: reason.id, from, to })
      toast.success('Đã lưu ngăn của loại nhập xuất')
      onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung; hộp giữ nguyên để sửa lại.
    } finally {
      inFlight.current = false
    }
  }

  const binSelect = (
    id: string,
    value: number | null,
    onChange: (value: number | null) => void,
    emptyLabel: string,
  ) => (
    <Select value={value ? String(value) : EMPTY} onValueChange={(v) => onChange(v === EMPTY ? null : Number(v))}>
      <SelectTrigger id={id} className="w-full">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={EMPTY}>{emptyLabel}</SelectItem>
        {BIN_OPTIONS.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  const fields: [string, string][] = [
    ['Mã', reason.code],
    ['Tên', reason.name],
    ['Loại phiếu', reason.doc_type_label ?? ''],
    ['Nhóm báo cáo', reason.report_group ? labelOf(STOCK_REPORT_GROUP, String(reason.report_group)) : ''],
    ['Tính hao hụt', yesNo(reason.is_loss)],
    ['Nhập giá 0', yesNo(reason.is_zero_cost)],
    ['Cần chứng từ gốc', yesNo(reason.needs_source)],
    ['Nạp sẵn', yesNo(reason.is_system)],
    ['Trạng thái', reason.is_active ? 'Đang dùng' : 'Ngừng dùng'],
    ['Thứ tự', reason.sort_order === undefined ? '' : String(reason.sort_order)],
  ]

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex flex-wrap items-center gap-2">
            Loại nhập xuất {reason.code}
            {locked && <Badge variant="secondary">Loại hệ thống</Badge>}
          </DialogTitle>
          <DialogDescription>{reason.name}</DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          <div className="grid gap-3 sm:grid-cols-2">
            {fields.map(([label, value]) => (
              <div key={label} className="space-y-1">
                <Label>{label}</Label>
                <ReadOnlyValue>{value}</ReadOnlyValue>
              </div>
            ))}
            <div className="space-y-1 sm:col-span-2">
              <Label>Mô tả</Label>
              <ReadOnlyValue multiline>{reason.description ?? ''}</ReadOnlyValue>
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-1">
              <Label htmlFor="reason-from-bin">Ngăn đi</Label>
              {fromEditable ? (
                binSelect('reason-from-bin', from, setFrom, 'Người lập chọn')
              ) : (
                <ReadOnlyValue>{fromBinLabel(reason)}</ReadOnlyValue>
              )}
            </div>
            <div className="space-y-1">
              <Label htmlFor="reason-to-bin">Ngăn đến</Label>
              {toEditable ? (
                binSelect('reason-to-bin', to, setTo, 'Kho đến người lập chọn')
              ) : (
                <ReadOnlyValue>{toBinLabel(reason)}</ReadOnlyValue>
              )}
            </div>
          </div>
          {locked && (
            <p className="flex gap-2 text-sm text-muted-foreground">
              <Info className="mt-0.5 size-4 shrink-0" />
              Loại hệ thống, không đổi ngăn ở đây; cần đổi thì báo quản trị hệ thống.
            </p>
          )}
          <p className="flex gap-2 text-sm text-muted-foreground">
            <Info className="mt-0.5 size-4 shrink-0" />
            Đổi ngăn chỉ áp cho lần lưu phiếu sau; phiếu đã lưu giữ nguyên ngăn cũ.
          </p>
          {showErrors && errors.length > 0 && (
            <ul
              role="alert"
              className="space-y-1.5 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {errors.map((text) => (
                <li key={text} className="flex gap-2">
                  <CircleAlert className="mt-0.5 size-4 shrink-0" />
                  <span>{text}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Đóng
          </Button>
          {(fromEditable || toEditable) && (
            <Button type="button" disabled={!changed || update.isPending} onClick={() => void save()}>
              {update.isPending && <Loader2 className="size-4 animate-spin" />}
              Lưu
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
