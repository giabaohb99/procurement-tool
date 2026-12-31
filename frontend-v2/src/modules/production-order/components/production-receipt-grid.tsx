import { Loader2, Plus, RotateCcw, Trash2 } from 'lucide-react'
import type { ReactNode } from 'react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { RECEIPT_KIND_LIST, RECEIPT_KINDS } from '../config/production-receipt-kinds'
import type { LabResult, ReceiptKind, ReceiptWarehouses } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { formatIsoDate, todayIso } from '../utils/parse-typed-date'
import {
  daysBetween,
  expiryOf,
  isCancelledRow,
  isInactiveRow,
  receiptQtyId,
  ROW_ERROR_FIELDS,
  sumReceipts,
  type ReceiptErrors,
  type ReceiptField,
  type ReceiptFields,
  type ReceiptRow,
} from '../utils/production-receipt-draft'
import { DateCellInput } from './date-cell-input'

const COLUMNS: LinesTableColumn[] = (
  [
    { key: 'no', header: 'Lần', width: 52, align: 'center', hideable: false, defaultPinned: true },
    { key: 'kind', header: 'Loại', width: 165, hideable: false, defaultPinned: true },
    { key: 'doc_date', header: 'Ngày *', width: 165, control: 'date', hideable: false },
    { key: 'stock_doc_code', header: 'Số phiếu', width: 105 },
    { key: 'from_warehouse', header: 'Kho xuất', width: 150, compactHidden: true },
    { key: 'to_warehouse', header: 'Kho nhận', width: 150, compactHidden: true },
    { key: 'qty', header: 'SL (chai, gói) *', width: 125, align: 'right', hideable: false },
    { key: 'cartons', header: 'SL (thùng)', width: 105, align: 'right', compactHidden: true },
    { key: 'lot_no', header: 'Mã lô', width: 130 },
    { key: 'mfg_date', header: 'Ngày sản xuất', width: 165, control: 'date' },
    { key: 'exp_date', header: 'Hạn sử dụng', width: 110, compactHidden: true },
    { key: 'days_left', header: 'HSD còn lại (ngày)', width: 105, align: 'right', compactHidden: true },
    { key: 'invoice_no', header: 'Số hóa đơn', width: 130 },
    { key: 'invoice_date', header: 'Ngày hóa đơn', width: 165, control: 'date' },
    { key: 'lab_request_code', header: 'Mã yêu cầu test Lab', width: 135, compactHidden: true },
    { key: 'lab_sent_date', header: 'Ngày gửi mẫu Lab', width: 165, control: 'date', compactHidden: true },
    { key: 'lab_reply_date', header: 'Ngày Lab phản hồi', width: 165, control: 'date', compactHidden: true },
    { key: 'lab_result', header: 'Kết quả Lab', width: 130 },
    { key: 'lab_resolved', header: 'Phương án khi không đạt', width: 165, compactHidden: true },
    { key: 'vehicle_no', header: 'Biển số', width: 120, compactHidden: true },
    { key: 'driver_name', header: 'Tài xế', width: 130, compactHidden: true },
    { key: 'note', header: 'Ghi chú', width: 180 },
    { key: 'state', header: 'Sổ kho', width: 260, hideable: false },
    { key: 'actions', header: 'Thao tác', width: 88, align: 'center', hideable: false },
  ] satisfies LinesTableColumn[]
).map((column) => ({ ...column, sortable: false }))

type DateField = 'doc_date' | 'mfg_date' | 'invoice_date' | 'lab_sent_date' | 'lab_reply_date'

/** Nhãn đọc máy của các ô ngày, ghép với số lần. */
const DATE_LABEL: Record<DateField, string> = {
  doc_date: 'Ngày',
  mfg_date: 'Ngày sản xuất',
  invoice_date: 'Ngày hóa đơn',
  lab_sent_date: 'Ngày gửi mẫu Lab',
  lab_reply_date: 'Ngày Lab phản hồi',
}

type TextField = 'lot_no' | 'invoice_no' | 'lab_request_code' | 'vehicle_no' | 'driver_name' | 'note'

/** Giới hạn ký tự theo cột dữ liệu (thiết kế dữ liệu mục 4.6). */
const TEXT_FIELDS: Record<TextField, { label: string; maxLength: number }> = {
  lot_no: { label: 'Mã lô', maxLength: 50 },
  invoice_no: { label: 'Số hóa đơn', maxLength: 255 },
  lab_request_code: { label: 'Mã yêu cầu test Lab', maxLength: 50 },
  vehicle_no: { label: 'Biển số', maxLength: 30 },
  driver_name: { label: 'Tài xế', maxLength: 100 },
  note: { label: 'Ghi chú', maxLength: 500 },
}

const LAB_RESULTS = ['(chưa có)', 'Đạt', 'Không đạt']
const LAB_RESOLVED = ['Chưa có', 'Đã có phương án']

function ledgerState(row: ReceiptRow, posting: boolean): { text: string; tone: StatusTone } {
  if (row.removed) return { text: 'Sẽ hủy phiếu', tone: 'danger' }
  if (row.restored) return { text: 'Sẽ thôi bỏ', tone: 'pending' }
  if (!row.saved) return { text: 'Chưa tạo phiếu', tone: 'pending' }
  if (row.change === 'stock') return { text: 'Có sửa, chờ cập nhật', tone: 'pending' }
  if (row.change === 'info') return { text: 'Có sửa, chưa lưu', tone: 'pending' }
  if (row.saved.state === 4) return { text: isCancelledRow(row) ? 'Chưa hủy được phiếu' : 'Vào sổ lỗi', tone: 'danger' }
  if (row.saved.state === 1 && posting) return { text: 'Đang ghi sổ', tone: 'progress' }
  if (row.saved.state === 1) return { text: 'Chờ vào sổ', tone: 'pending' }
  return { text: 'Đã vào sổ', tone: 'done' }
}

interface ProductionReceiptGridProps {
  rows: ReceiptRow[]
  canEdit: boolean
  /** Bấm *Làm lại* được cả khi bảng khóa vì đơn đã đóng hay hủy. */
  canRetry: boolean
  warehouses: ReceiptWarehouses
  shelfLifeDays: number | null
  packSize: number
  errors: Record<string, ReceiptErrors>
  /** Lần nhập đang ghi lại sổ. */
  retryingId: number | null
  onPatch: (row: ReceiptRow, patch: Partial<ReceiptFields>) => void
  onToggleRemove: (row: ReceiptRow) => void
  onAdd: (kind: ReceiptKind) => void
  onRetry: (receiptId: number) => void
  /** Ô ngày đang chứa chữ không đọc được thành ngày. */
  onDateInvalid: (row: ReceiptRow, field: ReceiptField, invalid: boolean) => void
}

/** Bảng *Nhập kho nhiều lần* gõ thẳng vào ô như Excel (thiết kế màn hình mục 5.1). Chỉ sửa nháp, không gọi máy chủ. */
export function ProductionReceiptGrid({
  rows,
  canEdit,
  canRetry,
  warehouses,
  shelfLifeDays,
  packSize,
  errors,
  retryingId,
  onPatch,
  onToggleRemove,
  onAdd,
  onRetry,
  onDateInvalid,
}: ProductionReceiptGridProps) {
  const today = todayIso()
  const totals = sumReceipts(rows)

  const renderCell = (key: string, row: ReceiptRow, index: number): ReactNode => {
    const position = index + 1
    const editable = canEdit && !isInactiveRow(row) && !isCancelledRow(row)
    const withError = (field: ReceiptField, control: ReactNode) => (
      <div className="space-y-1 text-left">
        {control}
        {errors[row.key]?.[field] && (
          <p data-receipt-error className="text-xs whitespace-normal text-destructive">
            {errors[row.key][field]}
          </p>
        )}
      </div>
    )

    if (key in DATE_LABEL) {
      const field = key as DateField
      if (!editable) return formatIsoDate(row[field])
      return withError(
        field,
        <DateCellInput
          size="sm"
          denseGrid
          aria-label={`${DATE_LABEL[field]} lần ${position}`}
          value={row[field]}
          onChange={(value) => onPatch(row, { [field]: value })}
          onInvalidChange={(invalid) => onDateInvalid(row, field, invalid)}
        />,
      )
    }
    if (key in TEXT_FIELDS) {
      const field = key as TextField
      if (!editable) return row[field]
      return withError(
        field,
        <Input
          aria-label={`${TEXT_FIELDS[field].label} lần ${position}`}
          className="h-8 px-2 text-sm"
          value={row[field]}
          maxLength={TEXT_FIELDS[field].maxLength}
          onChange={(event) => onPatch(row, { [field]: event.target.value })}
        />,
      )
    }

    const { label, from, to } = RECEIPT_KINDS[row.kind]
    switch (key) {
      case 'no':
        return position
      case 'kind':
        //  Phiếu kho đã lập theo loại cũ, đổi loại thì phải bỏ lần này rồi ghi lần khác.
        if (row.saved || !editable) return label
        return (
          <CellSelect
            ariaLabel={`Loại lần ${position}`}
            value={row.kind}
            options={RECEIPT_KIND_LIST.map((kind) => ({ value: kind, label: RECEIPT_KINDS[kind].label }))}
            onChange={(value) => onPatch(row, { kind: value as ReceiptKind })}
          />
        )
      case 'stock_doc_code':
        return row.saved?.stock_doc_code ? (
          <span className="font-semibold">{row.saved.stock_doc_code}</span>
        ) : (
          <span className="text-muted-foreground">chưa có</span>
        )
      case 'from_warehouse':
        return row.saved?.from_warehouse_label ?? (from && warehouses[from]?.label)
      case 'to_warehouse':
        return row.saved?.to_warehouse_label ?? warehouses[to]?.label
      case 'qty':
        if (!editable) return <span className="tabular-nums">{formatQty(row.qty)}</span>
        return withError(
          'qty',
          <NumberInput
            id={receiptQtyId(row.key)}
            aria-label={`Số lượng lần ${position}`}
            className={cn('h-8 px-2 text-right text-sm', errors[row.key]?.qty && 'border-destructive')}
            value={row.qty}
            onChange={(value) => onPatch(row, { qty: value })}
          />,
        )
      case 'cartons':
        return <span className="tabular-nums">{cartonText(row.qty, packSize)}</span>
      case 'exp_date':
        return formatIsoDate(expiryOf(row, shelfLifeDays))
      case 'days_left': {
        const expiry = expiryOf(row, shelfLifeDays)
        if (!expiry) return null
        const days = daysBetween(today, expiry)
        return <span className={cn('tabular-nums', days < 0 && 'text-destructive')}>{formatQty(days)}</span>
      }
      case 'lab_result':
        if (!editable) return row.lab_result === 0 ? '' : LAB_RESULTS[row.lab_result]
        return (
          <CellSelect
            ariaLabel={`Kết quả Lab lần ${position}`}
            value={row.lab_result}
            options={LAB_RESULTS.map((text, value) => ({ value, label: text }))}
            onChange={(value) => onPatch(row, { lab_result: value as LabResult })}
          />
        )
      case 'lab_resolved':
        if (row.lab_result !== 2) return null
        if (!editable) return LAB_RESOLVED[Number(row.lab_resolved)]
        return (
          <CellSelect
            ariaLabel={`Phương án khi không đạt lần ${position}`}
            value={Number(row.lab_resolved)}
            options={LAB_RESOLVED.map((text, value) => ({ value, label: text }))}
            onChange={(value) => onPatch(row, { lab_resolved: value === 1 })}
          />
        )
      case 'state':
        return (
          <div className="space-y-1">
            <LedgerCell row={row} canRetry={canRetry} retryingId={retryingId} onRetry={onRetry} />
            {ROW_ERROR_FIELDS.map(
              (field) =>
                errors[row.key]?.[field] && (
                  <p key={field} data-receipt-error className="text-xs whitespace-normal text-destructive">
                    {errors[row.key][field]}
                  </p>
                ),
            )}
          </div>
        )
      case 'actions':
        if (!canEdit) return null
        if (row.removed || isCancelledRow(row)) {
          const text = row.removed ? 'Bỏ hủy' : row.restored ? 'Vẫn bỏ' : 'Thôi bỏ'
          return (
            <Button type="button" variant="outline" size="sm" className="h-7 px-2" aria-label={`${text} lần ${position}`} onClick={() => onToggleRemove(row)}>
              {text}
            </Button>
          )
        }
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="size-8 text-destructive"
            title={row.saved ? 'Hủy lần nhập này' : 'Xóa dòng'}
            aria-label={`${row.saved ? 'Hủy' : 'Xóa'} lần ${position}`}
            onClick={() => onToggleRemove(row)}
          >
            <Trash2 className="size-4" />
          </Button>
        )
      default:
        return null
    }
  }

  return (
    <div className="space-y-2">
      <LinesTable
        columns={canEdit ? COLUMNS : COLUMNS.filter((column) => column.key !== 'actions')}
        rows={rows}
        storageKey="production-receipt-grid"
        rowKey={(row) => row.key}
        renderCell={renderCell}
        title={`Nhập kho nhiều lần (${rows.filter((row) => !isInactiveRow(row)).length} lần)`}
        actions={
          canEdit &&
          RECEIPT_KIND_LIST.map((kind) => (
            <Button key={kind} type="button" variant="outline" size="sm" onClick={() => onAdd(kind)}>
              <Plus className="size-4" />
              {RECEIPT_KINDS[kind].label}
            </Button>
          ))
        }
        rowClassName={(row) => (isInactiveRow(row) ? 'text-muted-foreground line-through' : undefined)}
        emptyMessage="Chưa có lần nhập kho nào."
      />
      <dl aria-label="Tổng các lần nhập" className="flex flex-wrap gap-x-4 gap-y-1 rounded-md bg-muted/50 px-3 py-2 text-sm">
        <Total label="Đã sản xuất" value={totals.produced} />
        <Total label="Có hóa đơn" value={totals.invoiced} />
        <Total label="Đã nhận về" value={totals.received} danger={totals.received < 0} />
        <Total label="Còn ở kho nơi gia công (kể cả mẫu)" value={totals.atProcessor} />
        {/*  Số ròng nhận về âm (nhận về ít hơn số đã trả lại): máy chủ sẽ từ chối lúc lưu, nên báo đỏ ngay khi gõ, vẫn hiện số
             (Agent 4 soát dev 28/12). Cùng ý câu máy chủ ở `receipt_sync.py`. */}
        {totals.received < 0 && (
          <p className="w-full text-destructive" role="alert">
            Số nhận về nhỏ hơn số đã trả lại nơi gia công. Bỏ hoặc giảm Trả hàng rồi mới lưu được.
          </p>
        )}
        {totals.atProcessor < 0 && <p className="w-full text-warning">Đang ghi nhận về nhiều hơn số đã sản xuất.</p>}
      </dl>
      <p className="text-xs text-muted-foreground">
        {canEdit
          ? 'Gõ thẳng vào ô như trên Excel. Kho, số thùng, hạn sử dụng máy tự tính. Đang gõ thì chưa có phiếu kho nào được tạo; lúc đóng hộp máy mới hỏi để tạo hoặc cập nhật phiếu kho.'
          : retryingId === null && 'Bạn chỉ xem được các lần nhập kho của dòng này.'}
      </p>
    </div>
  )
}

/** Ví dụ quy cách 100: 1.204 là *12 lẻ 4*. */
function cartonText(qty: number, packSize: number): string {
  if (packSize <= 0) return ''
  const loose = qty % packSize
  return `${formatQty(Math.floor(qty / packSize))}${loose > 0 ? ` lẻ ${formatQty(loose)}` : ''}`
}

function Total({ label, value, danger = false }: { label: string; value: number; danger?: boolean }) {
  return (
    <div className="flex gap-1.5">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={cn('font-semibold tabular-nums', danger ? 'text-destructive' : value < 0 && 'text-warning')}>
        {formatQty(value)}
      </dd>
    </div>
  )
}

function CellSelect({
  ariaLabel,
  value,
  options,
  onChange,
}: {
  ariaLabel: string
  value: number
  options: { value: number; label: string }[]
  onChange: (value: number) => void
}) {
  return (
    <Select value={String(value)} onValueChange={(next) => onChange(Number(next))}>
      <SelectTrigger size="sm" className="w-full px-2" aria-label={ariaLabel}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option.value} value={String(option.value)}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

/** Tình trạng với sổ kho; lỗi thì ghi lý do kèm nút làm lại. Dòng đang sửa dở phải lưu trước rồi mới làm lại được. */
function LedgerCell({
  row,
  canRetry,
  retryingId,
  onRetry,
}: {
  row: ReceiptRow
  canRetry: boolean
  retryingId: number | null
  onRetry: (receiptId: number) => void
}) {
  const state = ledgerState(row, row.saved !== null && retryingId === row.saved.id)
  const { saved } = row
  const stuck = saved !== null && (saved.state === 1 || saved.state === 4)
  return (
    //  `inline-block` để vạch gạch ngang của dòng đã bỏ không kẻ qua câu lỗi.
    <div className="inline-block space-y-1">
      <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[state.tone])}>
        {state.text}
      </Badge>
      {stuck && saved.sync_error && <p className="text-xs whitespace-normal text-destructive">{saved.sync_error}</p>}
      {stuck && Number(saved.posted_qty) !== Number(saved.qty) && (
        <p className="text-xs whitespace-normal text-muted-foreground">Trong sổ đang là {formatQty(saved.posted_qty)}</p>
      )}
      {stuck && canRetry && !row.removed && !row.restored && row.change === 'none' && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="h-7 px-2"
          disabled={retryingId !== null}
          onClick={() => onRetry(saved.id)}
        >
          {retryingId === saved.id ? <Loader2 className="size-4 animate-spin" /> : <RotateCcw className="size-4" />}
          Làm lại
        </Button>
      )}
    </div>
  )
}
