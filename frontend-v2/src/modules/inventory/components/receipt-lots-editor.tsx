import { Plus, Trash2 } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import {
  LOT_NO_MAX,
  lotRowHint,
  MAX_RECEIPT_LOTS,
  newLotRow,
  unassignedQty,
  withExpDate,
  withMfgDate,
  type ReceiptLotRow,
} from '../utils/receipt-lots'

interface ReceiptLotsEditorProps {
  rows: ReceiptLotRow[]
  onChange: (rows: ReceiptLotRow[]) => void
  /** Số nhận của cả lần (đơn vị ĐMH): dòng lô đầu điền sẵn số này, dòng sau điền phần còn chưa gán. */
  qty: number
  unit: string
  /** Số ngày hạn dùng của mã: có thì hạn dùng tự tính khi chọn ngày sản xuất. */
  shelfLifeDays?: number | null
}

const GRID = 'grid grid-cols-2 gap-2 sm:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)_minmax(0,1fr)_minmax(0,0.8fr)_auto]'

/**
 * Bảng lô của hộp *Ghi lần nhận* (bao-CR-810, thiết kế 08 mục 5). KHÔNG bắt buộc: chưa bấm *Thêm lô* thì hộp ghi như cũ. Mỗi
 * dòng là Số lô / Ngày sản xuất / Hạn dùng / Số lượng; tổng nhỏ hơn số nhận thì báo *Còn N chưa gán lô* (máy ghi phần đó thành
 * dòng không lô). Lỗi của bảng bày ở danh sách lỗi chung của hộp (`lotErrors`).
 */
export function ReceiptLotsEditor({ rows, onChange, qty, unit, shelfLifeDays }: ReceiptLotsEditorProps) {
  const rest = unassignedQty(qty, rows)
  const add = () => onChange([...rows, newLotRow(rows.length === 0 ? Math.max(qty, 0) : Math.max(rest, 0))])
  const update = (key: number, next: (row: ReceiptLotRow) => ReceiptLotRow) =>
    onChange(rows.map((row) => (row.key === key ? next(row) : row)))
  const remove = (key: number) => onChange(rows.filter((row) => row.key !== key))

  if (rows.length === 0) {
    return (
      <div className="flex flex-wrap items-center gap-2">
        <Button type="button" variant="outline" size="sm" onClick={add}>
          <Plus className="size-4" />
          Thêm lô
        </Button>
        <span className="text-xs text-muted-foreground">Không bắt buộc. Hàng có số lô, hạn dùng thì bấm để ghi.</span>
      </div>
    )
  }

  return (
    <div className="space-y-2 rounded-md border p-3">
      <div className="text-sm font-medium">Lô hàng (không bắt buộc)</div>
      <div className={cn(GRID, 'hidden text-xs text-muted-foreground sm:grid')} aria-hidden>
        <span>Số lô</span>
        <span>Ngày sản xuất</span>
        <span>Hạn dùng</span>
        <span>Số lượng ({unit || 'đơn vị ĐMH'})</span>
        <span className="w-8" />
      </div>
      {rows.map((row, index) => {
        const n = index + 1
        const ids = { lot: `receipt-lot-no-${row.key}`, mfg: `receipt-lot-mfg-${row.key}`, exp: `receipt-lot-exp-${row.key}` }
        const hint = lotRowHint(row)
        return (
          <div key={row.key} className={GRID}>
            <div>
              <Label htmlFor={ids.lot} className="sr-only">
                Số lô dòng {n}
              </Label>
              <Input
                id={ids.lot}
                className="h-8"
                placeholder="Số lô"
                maxLength={LOT_NO_MAX}
                value={row.lotNo}
                onChange={(event) => update(row.key, (r) => ({ ...r, lotNo: event.target.value }))}
              />
            </div>
            <div>
              <Label htmlFor={ids.mfg} className="sr-only">
                Ngày sản xuất dòng {n}
              </Label>
              <DatePicker
                id={ids.mfg}
                size="sm"
                placeholder="Ngày sản xuất"
                value={row.mfgDate}
                onChange={(value) => update(row.key, (r) => withMfgDate(r, value, shelfLifeDays))}
              />
            </div>
            <div>
              <Label htmlFor={ids.exp} className="sr-only">
                Hạn dùng dòng {n}
              </Label>
              <DatePicker
                id={ids.exp}
                size="sm"
                placeholder="Hạn dùng"
                value={row.expDate}
                onChange={(value) => update(row.key, (r) => withExpDate(r, value))}
              />
            </div>
            <NumberInput
              aria-label={`Số lượng lô dòng ${n}`}
              className="h-8"
              placeholder="Số lượng"
              value={row.qty}
              onChange={(value) => update(row.key, (r) => ({ ...r, qty: value }))}
            />
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="size-8 text-muted-foreground"
              aria-label={`Bỏ dòng lô ${n}`}
              title="Bỏ dòng lô này"
              onClick={() => remove(row.key)}
            >
              <Trash2 className="size-4" />
            </Button>
            {hint && (
              <p className="col-span-full text-xs text-warning">
                Dòng {n} {hint}.
              </p>
            )}
          </div>
        )
      })}
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <Button type="button" variant="outline" size="sm" disabled={rows.length >= MAX_RECEIPT_LOTS} onClick={add}>
          <Plus className="size-4" />
          Thêm lô
        </Button>
        {qty > 0 && rest > 0 && (
          <span className="text-xs text-warning">
            Còn {formatQuantity(rest)} {unit} chưa gán lô; máy ghi phần này thành hàng không lô.
          </span>
        )}
        {qty > 0 && rest === 0 && (
          <span className="text-xs text-muted-foreground">
            Đã gán lô đủ {formatQuantity(qty)} {unit}.
          </span>
        )}
      </div>
      {shelfLifeDays ? (
        <p className="text-xs text-muted-foreground">
          Mã này hạn dùng {shelfLifeDays} ngày: chọn ngày sản xuất thì máy tự điền hạn dùng, sửa lại được.
        </p>
      ) : null}
    </div>
  )
}
