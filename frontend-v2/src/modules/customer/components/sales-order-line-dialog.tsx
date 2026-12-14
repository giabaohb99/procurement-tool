import { useRef, useState, type ReactNode } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Plus, Save } from 'lucide-react'
import { toast } from 'sonner'

import type { ProductOption } from '@/modules/inventory/api/inventory-catalog-api'
import { InventoryProductPicker } from '@/modules/inventory/components/inventory-product-picker'
import { queryKeys } from '@/shared/constants/query-keys'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput, PRICE_MAX_DECIMALS } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatPercent, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { salesOrderApi } from '../api/sales-order-api'
import { useSalesOrderFormulaLines, useStockCheck } from '../hooks/use-sales-orders'
import type { SalesOrder, SalesOrderLine, SalesOrderLineBatch, SalesOrderPickOptions } from '../types/sales-order'
import { sumBatches } from '../utils/sales-order-form'
import { computeLineAmount } from '../utils/sales-order-rules'
import { SalesOrderLineBatchesTable } from './sales-order-line-batches-table'
import { StockChoiceControl } from './stock-choice-control'

interface SalesOrderLineDialogProps {
  /** Dòng đang mở; dòng mới truyền dòng rỗng. */
  line: SalesOrderLine
  order?: SalesOrder
  /** Công ty đặt hàng đang chọn trên đơn (đối chiếu tồn kho theo công ty này). */
  companyId: number
  /** Kinh doanh sửa được dòng (đơn nháp / trả lại + quyền sửa). */
  editable: boolean
  pick?: SalesOrderPickOptions
  /** Phía sản xuất ghi được nội dung bổ sung và các lần sản xuất (quyền `production_order.write`, đơn đã gửi SX). */
  canWriteProduction: boolean
  /** Người xem thấy phần nhận hàng của sản xuất (kho, vận chuyển, chi phí, hóa đơn) — quyền `production_order.read`. */
  productionDetail: boolean
  onApply: (line: SalesOrderLine) => void
  /** Áp dụng rồi lưu cả đơn (nút Lưu đơn). */
  onApplyAndSave?: (line: SalesOrderLine) => void
  /** Phía sản xuất lưu xong — trả lại đơn mới từ máy chủ. */
  onSaved: (order: SalesOrder) => void
  onClose: () => void
}

const EMPTY_BATCH: SalesOrderLineBatch = {
  ready_date: null,
  ready_qty: 0,
  received_date: null,
  received_qty: 0,
  note: '',
  committed_date: null,
  std_days: 0,
}

function Field({ label, required, wide, children }: { label: string; required?: boolean; wide?: boolean; children: ReactNode }) {
  return (
    <div className={cn('space-y-1.5', wide && 'md:col-span-2')}>
      <Label>
        {label}
        {required && <RequiredMark hint="Bắt buộc" />}
      </Label>
      {children}
    </div>
  )
}

/**
 * Popup *Chi tiết dòng* của đơn hàng (khuôn Chi tiết dòng của Đơn mua hàng): phần **Thông tin sản phẩm** (mã hàng, tên pháp
 * lý, dòng công thức, màu BTP, NCC đề xuất và chuyên viên SX phụ trách, yêu cầu khác, giá bán, tồn) và bảng **Các lần sản xuất**
 * (ngày + SL sẵn kho NCC, ngày + SL đã nhận). Dòng công thức chọn theo tên pháp lý — mã ruột là bảo mật cấp 2 nên không hiện;
 * chọn dòng thì Màu BTP ruột chạy theo. Chặn đóng bằng Esc / bấm nền khi đang sửa dở (sổ `/ui` C-01).
 */
export function SalesOrderLineDialog({
  line: initial,
  order,
  companyId,
  editable,
  pick,
  canWriteProduction,
  productionDetail,
  onApply,
  onApplyAndSave,
  onSaved,
  onClose,
}: SalesOrderLineDialogProps) {
  const qc = useQueryClient()
  const [line, setLine] = useState<SalesOrderLine>(initial)
  const [dirty, setDirty] = useState(false)
  const [batches, setBatches] = useState<SalesOrderLineBatch[]>(initial.batches ?? [])
  const [batchesDirty, setBatchesDirty] = useState(false)
  const [note, setNote] = useState(initial.production_note ?? '')
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const canWriteLineProduction = canWriteProduction && !!line.id && !!order

  const [stockCheck] = useStockCheck([line], companyId, order?.id ?? 0, editable)
  const { data: formula } = useSalesOrderFormulaLines(line.legal_name, line.product_code, editable)
  const formulaOptions = (formula?.items ?? []).map((f) => ({
    value: f.line,
    label: f.line,
    hint: [f.btp_color, f.used_by.length ? `đang dùng ở ${f.used_by.join(', ')}` : ''].filter(Boolean).join(' · '),
  }))
  if (line.formula_line && !formulaOptions.some((o) => o.value === line.formula_line)) {
    formulaOptions.unshift({ value: line.formula_line, label: line.formula_line, hint: '' })
  }
  const supplierOptions = (pick?.suppliers ?? []).map((s) => ({
    value: String(s.id),
    label: s.code || s.name,
    hint: s.outsourced ? `${s.name} · đã gia công` : s.name,
  }))
  if (line.proposed_supplier_id && !supplierOptions.some((o) => o.value === String(line.proposed_supplier_id))) {
    supplierOptions.unshift({
      value: String(line.proposed_supplier_id),
      label: line.proposed_supplier_name || `NCC #${line.proposed_supplier_id}`,
      hint: '',
    })
  }

  const patch = (value: Partial<SalesOrderLine>) => {
    setLine((l) => ({ ...l, ...value }))
    setDirty(true)
  }
  const pickFormula = (value: string) => {
    const color = formula?.items.find((f) => f.line === value)?.btp_color ?? ''
    patch(color ? { formula_line: value, btp_color: color } : { formula_line: value })
  }
  const pickProduct = async (p: ProductOption) => {
    const legal = (p.legal_name ?? '').trim()
    patch({ product_code: p.code, product_name: p.name, unit: line.unit || p.unit, legal_name: legal, formula_line: '', stock_choice: 0, stock_use_qty: 0 })
    if (!legal) return
    //  Dòng công thức mặc định của mã vừa chọn (ruột trong BĐM của mã), kèm màu BTP.
    try {
      const found = await qc.fetchQuery({
        queryKey: queryKeys.crm.formulaLines(legal, p.code),
        queryFn: () => salesOrderApi.formulaLines(legal, p.code),
        staleTime: 5 * 60_000,
      })
      const hit = found.items.find((f) => f.line === found.default_line)
      if (hit) patch(hit.btp_color ? { formula_line: hit.line, btp_color: hit.btp_color } : { formula_line: hit.line })
    } catch {
      //  Lỗi đã được lớp gọi API báo; người dùng vẫn tự chọn dòng được.
    }
  }

  const run = async (label: string, call: () => Promise<SalesOrder>, done: () => void) => {
    if (busyRef.current) return
    busyRef.current = true
    setBusy(true)
    try {
      const saved = await call()
      toast.success(label)
      done()
      onSaved(saved)
    } catch {
      //  Lớp gọi API đã báo lỗi.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }
  const saveBatches = () => {
    if (!order || !line.id) return
    const lineId = line.id
    void run('Đã lưu các lần sản xuất', () => salesOrderApi.setLineBatches(order.id, lineId, batches), () =>
      setBatchesDirty(false),
    )
  }
  const saveNote = () => {
    if (!order || !line.id) return
    const lineId = line.id
    void run('Đã lưu nội dung bổ sung', () => salesOrderApi.setLineProductionNote(order.id, lineId, note.trim()), () => {})
  }
  const anyDirty = dirty || batchesDirty || note.trim() !== (initial.production_note ?? '')
  const requestClose = async () => {
    if (anyDirty && !(await confirm({ title: 'Bỏ thay đổi?', message: 'Dòng hàng đang sửa dở. Đóng sẽ mất các thay đổi chưa áp dụng.', confirmLabel: 'Bỏ thay đổi', tone: 'danger' }))) {
      return
    }
    onClose()
  }
  const ready = sumBatches(batches, 'ready_qty')
  const received = sumBatches(batches, 'received_qty')
  const canApply = !!line.product_code && Number(line.qty) > 0

  const text = (key: 'line_code' | 'btp_color' | 'sample_note' | 'unit', max: number, placeholder?: string) =>
    editable ? (
      <Input aria-label={key} maxLength={max} placeholder={placeholder} value={line[key]} onChange={(e) => patch({ [key]: e.target.value })} />
    ) : (
      <ReadOnlyValue>{line[key]}</ReadOnlyValue>
    )
  const area = (key: 'other_requirements' | 'customer_materials' | 'extra_packaging', max: number, placeholder: string) =>
    editable ? (
      <Textarea aria-label={placeholder} rows={2} maxLength={max} placeholder={placeholder} value={line[key]} onChange={(e) => patch({ [key]: e.target.value })} />
    ) : (
      <ReadOnlyValue multiline>{line[key] || <span className="font-normal text-muted-foreground">{placeholder}</span>}</ReadOnlyValue>
    )
  const date = (key: 'expected_collect_date' | 'sellout_date' | 'stock_sellout_date') =>
    editable ? (
      <DatePicker value={line[key] ?? ''} clearable onChange={(v) => patch({ [key]: v || null })} />
    ) : (
      <ReadOnlyValue>{formatDate(line[key])}</ReadOnlyValue>
    )
  const num = (key: 'qty' | 'unit_price' | 'stock_qty' | 'discount_pct' | 'vat_pct', opts?: { price?: boolean; max?: number }) =>
    editable ? (
      <NumberInput
        aria-label={key}
        value={line[key]}
        max={opts?.max}
        maxDecimals={opts?.price ? PRICE_MAX_DECIMALS : undefined}
        onChange={(v) => patch({ [key]: v })}
      />
    ) : (
      <ReadOnlyValue>
        {key === 'unit_price' ? formatUnitPrice(line[key]) : key === 'discount_pct' || key === 'vat_pct' ? formatPercent(line[key]) : formatQuantity(line[key])}
      </ReadOnlyValue>
    )

  return (
    <Dialog open onOpenChange={(open) => !open && void requestClose()}>
      <DialogContent
        className="flex max-h-[92vh] w-[1100px] max-w-[96vw] flex-col gap-0 p-0 sm:max-w-[96vw]"
        onEscapeKeyDown={(e) => anyDirty && e.preventDefault()}
        onInteractOutside={(e) => e.preventDefault()}
      >
        <DialogHeader className="border-b px-5 py-3.5">
          <DialogTitle className="text-navy dark:text-foreground">
            Chi tiết dòng: {line.product_name || line.product_code || 'Dòng hàng mới'}
          </DialogTitle>
          <DialogDescription>
            SL đặt {formatQuantity(line.qty) || 0} · Đã sẵn kho {formatQuantity(ready) || 0} · Đã nhận {formatQuantity(received) || 0} ·
            Còn lại {formatQuantity(Math.max(Number(line.qty) - received, 0)) || 0}
          </DialogDescription>
        </DialogHeader>

        <div className="min-w-0 flex-1 space-y-5 overflow-y-auto px-5 py-4">
          <section className="space-y-3">
            <h4 className="text-sm font-semibold text-navy dark:text-foreground">Thông tin sản phẩm</h4>
            <div className="grid gap-x-4 gap-y-3 md:grid-cols-2">
              <Field label="Mã hàng" required={editable} wide>
                {editable ? (
                  <InventoryProductPicker code={line.product_code} name={line.product_name} onPick={(p) => void pickProduct(p)} />
                ) : (
                  <ReadOnlyValue>{line.product_code}</ReadOnlyValue>
                )}
              </Field>
              <Field label="Tên SP">
                <ReadOnlyValue multiline>{line.product_name}</ReadOnlyValue>
              </Field>
              <Field label="Tên pháp lý">
                <ReadOnlyValue multiline>{line.legal_name}</ReadOnlyValue>
              </Field>
              <Field label="Dòng công thức">
                {editable && formulaOptions.length > 0 ? (
                  <SearchSelect
                    ariaLabel="Dòng công thức"
                    value={line.formula_line}
                    options={formulaOptions}
                    placeholder="Chọn dòng theo tên pháp lý…"
                    clearable
                    onChange={pickFormula}
                  />
                ) : editable ? (
                  <Input
                    aria-label="Dòng công thức"
                    maxLength={255}
                    placeholder="Mã yêu cầu Lab hoặc Cùng ruột HHxxxx"
                    value={line.formula_line}
                    onChange={(e) => patch({ formula_line: e.target.value })}
                  />
                ) : (
                  <ReadOnlyValue>{line.formula_line}</ReadOnlyValue>
                )}
              </Field>
              <Field label="Màu BTP ruột">{text('btp_color', 100, 'Chạy theo dòng công thức')}</Field>
              <Field label="ĐVT">{text('unit', 25)}</Field>
              <Field label="SL đặt (gồm khuyến mãi)" required={editable}>
                {num('qty')}
              </Field>
              {editable && line.product_code && Number(line.qty) > 0 && (
                <Field label="Dùng tồn kho thành phẩm" wide>
                  <div className="rounded-md border p-3">
                    <StockChoiceControl line={line} check={stockCheck} onChange={patch} />
                  </div>
                </Field>
              )}
              <Field label="NCC thành phẩm đề xuất">
                {editable ? (
                  <SearchSelect
                    ariaLabel="NCC thành phẩm đề xuất"
                    value={line.proposed_supplier_id ? String(line.proposed_supplier_id) : ''}
                    options={supplierOptions}
                    placeholder="Không đề xuất"
                    clearable
                    onChange={(v) => patch({ proposed_supplier_id: v ? Number(v) : 0, coordinator_name: '' })}
                  />
                ) : (
                  <ReadOnlyValue>{line.proposed_supplier_name}</ReadOnlyValue>
                )}
              </Field>
              <Field label="Chuyên viên SX phụ trách">
                <ReadOnlyValue>
                  {line.coordinator_name ||
                    (line.proposed_supplier_id ? (
                      <span className="font-normal text-muted-foreground">Theo NCC đề xuất, cập nhật khi lưu</span>
                    ) : (
                      ''
                    ))}
                </ReadOnlyValue>
              </Field>
              <Field label="Mã YC dòng">{text('line_code', 30, 'Mã đơn trên sổ cũ, nếu có')}</Field>
              <Field label="Lấy mẫu">{text('sample_note', 255, 'Nhu cầu lấy mẫu lưu / theo yêu cầu khách')}</Field>
              <div className="space-y-1.5 md:col-span-2">
                <Label>Yêu cầu khác</Label>
                {area('other_requirements', 1000, 'Lịch nhận chia nhiều lần, lấy hóa đơn khi giao, check lùi date, đóng tròn thùng…')}
                <div className="grid gap-3 md:grid-cols-2">
                  {area('customer_materials', 500, 'NVL khách mang qua (ghi rõ chi tiết)')}
                  {area('extra_packaging', 500, 'VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng)')}
                </div>
              </div>
              <Field label="Giá bán KH">{num('unit_price', { price: true })}</Field>
              <Field label="Dự kiến ngày thu tiền">{date('expected_collect_date')}</Field>
              <Field label="Dự kiến ngày ra hết hàng">{date('sellout_date')}</Field>
              <Field label="SL tồn">{num('stock_qty')}</Field>
              <Field label="Ngày dự kiến ra hết tồn">{date('stock_sellout_date')}</Field>
              <Field label="Chiết khấu % · Thuế %">
                <div className="grid grid-cols-2 gap-2">
                  {num('discount_pct', { max: 100 })}
                  {num('vat_pct', { max: 99.99 })}
                </div>
              </Field>
              <Field label="Thành tiền (tạm tính)">
                <ReadOnlyValue>{formatMoney(computeLineAmount(line).amount) || '0'}</ReadOnlyValue>
              </Field>
              <Field label="Nội dung bổ sung theo yêu cầu của SX (nếu có)" wide>
                {canWriteLineProduction ? (
                  <div className="space-y-2">
                    <Textarea
                      aria-label="Nội dung bổ sung theo yêu cầu của SX"
                      rows={2}
                      maxLength={1000}
                      placeholder="Những nội dung sản xuất cần kinh doanh cập nhật thêm"
                      value={note}
                      onChange={(e) => setNote(e.target.value)}
                    />
                    <Button type="button" size="sm" variant="outline" disabled={busy || note.trim() === (initial.production_note ?? '')} onClick={saveNote}>
                      <Save />
                      Lưu ghi chú
                    </Button>
                  </div>
                ) : (
                  <ReadOnlyValue multiline>{line.production_note}</ReadOnlyValue>
                )}
              </Field>
            </div>
          </section>

          <section className="space-y-3 border-t pt-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h4 className="text-sm font-semibold text-navy dark:text-foreground">Các lần sản xuất và nhận hàng</h4>
              {canWriteLineProduction && (
                <div className="flex gap-2">
                  <Button type="button" size="sm" variant="outline" onClick={() => {
                    setBatches((rows) => [...rows, { ...EMPTY_BATCH, std_days: rows.at(-1)?.std_days ?? 0 }])
                    setBatchesDirty(true)
                  }}>
                    <Plus />
                    Thêm lần
                  </Button>
                  <Button type="button" size="sm" disabled={busy || !batchesDirty} onClick={saveBatches}>
                    <Save />
                    Lưu các lần SX
                  </Button>
                </div>
              )}
            </div>
            {!line.id && <p className="text-xs text-muted-foreground">Lưu đơn để phía sản xuất ghi các lần sản xuất.</p>}
            <SalesOrderLineBatchesTable
              batches={batches}
              line={line}
              orderDate={order?.order_date}
              salesDueDate={order?.production_due}
              editable={canWriteLineProduction}
              productionDetail={productionDetail}
              carriers={pick?.carriers}
              onChange={(next) => {
                setBatches(next)
                setBatchesDirty(true)
              }}
            />
            {batches.length > 0 && (
              <p className={cn('text-right text-sm', received > ready && 'text-destructive')}>
                Tổng sẵn kho <b className="tabular-nums">{formatQuantity(ready) || 0}</b> · Tổng đã nhận{' '}
                <b className="tabular-nums">{formatQuantity(received) || 0}</b>
              </p>
            )}
          </section>
        </div>

        <DialogFooter className="border-t px-5 py-3">
          <Button type="button" variant="outline" onClick={() => void requestClose()}>
            Đóng
          </Button>
          {editable && (
            <Button type="button" variant="outline" disabled={!canApply} onClick={() => onApply(line)}>
              Áp dụng
            </Button>
          )}
          {editable && onApplyAndSave && (
            <Button type="button" disabled={!canApply} onClick={() => onApplyAndSave(line)}>
              <Save />
              Lưu đơn
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
