import { Loader2, Plus, Trash2 } from 'lucide-react'
import { useMemo, useRef, useState, type ReactNode } from 'react'
import type { FieldErrors } from 'react-hook-form'
import { toast } from 'sonner'

import { notifyInvalidForm } from '@/shared/crud/form-invalid-toast'
import {
  BTP_SOURCE,
  PRODUCTION_LINE_STAGE,
  RECEIPT_INVOICE_STATUS,
  type StatusOption,
} from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useSupplierOptions } from '../hooks/use-supplier-options'
import type { ProductionOrder, ProductionOrderLine, ProductionOrderLineBatch } from '../types/production-order'
import {
  diffLineCoordinationForm,
  toLineCoordinationForm,
  validateLineCoordinationForm,
  type LineCoordinationForm,
} from '../utils/line-coordination-form'
import { sumBatchQty, validateBatches } from '../utils/receipt-history'
import { CoordinationField } from './coordination-field'
import { CoordinationInfo } from './coordination-info'

/** Lần mới chưa có `id` — máy chủ thêm mới. Lần đã có giữ nguyên object (kể cả các cột popup không bày) khi sửa. */
const EMPTY_BATCH: ProductionOrderLineBatch = {
  ready_date: null,
  ready_qty: 0,
  received_date: null,
  received_qty: 0,
  note: '',
  committed_date: null,
  std_days: 0,
}

interface ProductionOrderCoordinationDialogProps {
  order: ProductionOrder
  line: ProductionOrderLine
  /** Có `production_order.write`, đơn còn mở và đã phân bổ điều phối. Sai thì chỉ xem. */
  editable: boolean
  onClose: () => void
}

/** Ô chọn mã CỐ ĐỊNH ngắn (sổ `/ui` UX-03: bộ mã tĩnh vài mục mới dùng `Select` trơn). 0 = chưa chọn. */
function CodeSelect({
  id,
  value,
  options,
  onChange,
}: {
  id: string
  value: number
  options: readonly StatusOption[]
  onChange: (value: number) => void
}) {
  return (
    <Select value={value > 0 ? String(value) : ''} onValueChange={(v) => onChange(Number(v) || 0)}>
      <SelectTrigger id={id} className="w-full">
        <SelectValue placeholder="Chọn…" />
      </SelectTrigger>
      <SelectContent>
        {options.map((o) => (
          <SelectItem key={o.value} value={o.value}>
            {o.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

function SectionTitle({ children, extra }: { children: ReactNode; extra?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2">
      <h4 className="text-sm font-semibold text-navy dark:text-foreground">{children}</h4>
      {extra}
    </div>
  )
}

/**
 * Popup *Điều phối dòng* của sổ điều phối (khuôn Chi tiết dòng — sổ `/ui` C-11): thông tin Kinh doanh khai ở dòng đơn CRM (chỉ
 * xem), nhóm *Kế hoạch sản xuất*, nhóm *Kế hoạch nhận hàng* và bảng *Các lần sản xuất và nhận hàng*. Lưu: PATCH đúng các cột đã
 * đổi của dòng, rồi thay cả bộ các lần qua đường batches của dòng đơn CRM. Đóng theo C-01 (chặn Esc / bấm nền, sửa dở thì hỏi);
 * còn ô sai thì báo nổi giữa đầu trang (C-10). Chặn bấm đúp bằng `useRef` trong `useCoordinationAction`.
 */
export function ProductionOrderCoordinationDialog({ order, line, editable, onClose }: ProductionOrderCoordinationDialogProps) {
  const { run, busy } = useCoordinationAction()
  const savingRef = useRef(false)
  const initial = useMemo(() => toLineCoordinationForm(line), [line])
  const [form, setForm] = useState<LineCoordinationForm>(initial)
  const [batches, setBatches] = useState<ProductionOrderLineBatch[]>(line.batches ?? [])
  const [batchesDirty, setBatchesDirty] = useState(false)
  const { options: supplierOptions } = useSupplierOptions(
    line.actual_supplier_id ? [{ id: line.actual_supplier_id, name: line.actual_supplier_name ?? '' }] : [],
  )

  const patch = diffLineCoordinationForm(initial, form)
  const fieldsDirty = Object.keys(patch).length > 0
  const dirty = editable && (fieldsDirty || batchesDirty)
  const canSaveBatches = editable && order.sales_order_id > 0 && line.sales_order_line_id > 0
  const sales = line.sales
  const readyTotal = sumBatchQty(batches, 'ready_qty')
  const receivedTotal = sumBatchQty(batches, 'received_qty')

  const set = <K extends keyof LineCoordinationForm>(key: K, value: LineCoordinationForm[K]) =>
    setForm((prev) => ({ ...prev, [key]: value }))
  const patchBatch = (index: number, value: Partial<ProductionOrderLineBatch>) => {
    setBatches((rows) => rows.map((b, i) => (i === index ? { ...b, ...value } : b)))
    setBatchesDirty(true)
  }

  //  Lần đã lưu (có id) bị xóa thì lưu xong máy chủ xóa luôn phiếu giao đính kèm — hỏi trước, lần mới thì xóa thẳng.
  const removeBatch = async (index: number) => {
    const target = batches[index]
    if (target?.id && !(await confirm({ message: `Xóa lần ${index + 1}? Lưu xong, phiếu giao đính kèm lần này cũng bị xóa.` }))) {
      return
    }
    setBatches((rows) => rows.filter((_, j) => j !== index))
    setBatchesDirty(true)
  }

  const requestClose = async () => {
    if (busy) return
    if (dirty && !(await confirm({ message: 'Bạn đã sửa dở dòng này. Đóng và bỏ thay đổi?' }))) return
    onClose()
  }

  const save = async () => {
    if (savingRef.current) return
    const fieldError = validateLineCoordinationForm(form)
    const batchError = batchesDirty ? validateBatches(batches) : ''
    if (fieldError || batchError) {
      notifyInvalidForm({ form: { type: 'validate', message: fieldError || batchError } } as FieldErrors)
      return
    }
    savingRef.current = true
    try {
      if (fieldsDirty) {
        const saved = await run(() => productionOrderApi.updateLine(order.id, line.id, patch))
        if (!saved) return
      }
      if (batchesDirty && canSaveBatches) {
        //  Cột đã lưu mà các lần lỗi thì giữ popup để sửa tiếp; lưu lại lần nữa chỉ gửi lại đúng giá trị đó, vô hại.
        const saved = await run(() =>
          productionOrderApi.setLineBatches(order.sales_order_id, line.sales_order_line_id, batches),
        )
        if (!saved) return
      }
      toast.success('Đã lưu điều phối dòng')
      onClose()
    } finally {
      savingRef.current = false
    }
  }

  return (
    <Dialog open onOpenChange={(next) => !next && void requestClose()}>
      <DialogContent
        className="max-h-[92vh] gap-0 overflow-y-auto p-0 sm:max-w-4xl"
        onInteractOutside={(e) => e.preventDefault()}
        onEscapeKeyDown={(e) => e.preventDefault()}
      >
        <DialogHeader className="border-b px-5 py-4">
          <DialogTitle>Điều phối dòng {line.product_code}</DialogTitle>
          <DialogDescription>
            {line.product_name} · {formatQuantity(line.qty_needed)} {line.unit} cần sản xuất
            {editable ? '' : ' · chỉ xem'}
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-5 px-5 py-4">
          <section className="space-y-3">
            <SectionTitle>Thông tin Kinh doanh</SectionTitle>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              <CoordinationInfo label="Mã YC dòng">{sales?.line_code}</CoordinationInfo>
              <CoordinationInfo label="Tên pháp lý">{sales?.legal_name}</CoordinationInfo>
              <CoordinationInfo label="Dòng công thức">{sales?.formula_line}</CoordinationInfo>
              <CoordinationInfo label="Màu BTP">{sales?.btp_color}</CoordinationInfo>
              <CoordinationInfo label="NCC đề xuất">{sales?.proposed_supplier_name}</CoordinationInfo>
              <CoordinationInfo label="Nhân viên điều phối">{line.coordinator_name}</CoordinationInfo>
              {sales?.other_requirements && (
                <CoordinationInfo label="Yêu cầu khác" className="sm:col-span-2 lg:col-span-3" multiline>
                  {sales.other_requirements}
                </CoordinationInfo>
              )}
              {sales?.customer_materials && (
                <CoordinationInfo label="NVL khách mang qua" className="lg:col-span-1" multiline>
                  {sales.customer_materials}
                </CoordinationInfo>
              )}
              {sales?.extra_packaging && (
                <CoordinationInfo label="VTBB phát sinh" multiline>
                  {sales.extra_packaging}
                </CoordinationInfo>
              )}
              {sales?.production_note && (
                <CoordinationInfo label="Ghi chú sản xuất" multiline>
                  {sales.production_note}
                </CoordinationInfo>
              )}
            </div>
          </section>

          <section className="space-y-3 border-t pt-4">
            <SectionTitle>Kế hoạch sản xuất</SectionTitle>
            {editable ? (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <CoordinationField label="NCC sản xuất thực tế" htmlFor="pcd-supplier" className="sm:col-span-2 lg:col-span-1">
                  <SearchSelect
                    id="pcd-supplier"
                    value={form.actual_supplier_id > 0 ? String(form.actual_supplier_id) : ''}
                    options={supplierOptions}
                    clearable
                    placeholder="Chọn NCC…"
                    searchPlaceholder="Tìm tên hoặc mã NCC…"
                    onChange={(v) => set('actual_supplier_id', Number(v) || 0)}
                  />
                </CoordinationField>
                <CoordinationField label="Trạng thái đơn" htmlFor="pcd-stage">
                  <CodeSelect id="pcd-stage" value={form.stage} options={PRODUCTION_LINE_STAGE} onChange={(v) => set('stage', v)} />
                </CoordinationField>
                <CoordinationField label="Ngày NCC xác nhận đủ NVL" htmlFor="pcd-mat-date">
                  <DatePicker id="pcd-mat-date" value={form.materials_ready_date} onChange={(v) => set('materials_ready_date', v)} />
                </CoordinationField>
                <CoordinationField label="SL đủ NVL" htmlFor="pcd-mat-qty">
                  <NumberInput id="pcd-mat-qty" value={form.qty_materials_ready} onChange={(v) => set('qty_materials_ready', v)} />
                </CoordinationField>
                <CoordinationField label="Ngày sẵn kho NCC" htmlFor="pcd-ready-date">
                  <DatePicker id="pcd-ready-date" value={form.supplier_ready_date} onChange={(v) => set('supplier_ready_date', v)} />
                </CoordinationField>
                <CoordinationField label="Diễn giải biến động KHSX" htmlFor="pcd-plan-note" className="sm:col-span-2 lg:col-span-3">
                  <Textarea
                    id="pcd-plan-note"
                    rows={2}
                    maxLength={1000}
                    value={form.plan_note}
                    onChange={(e) => set('plan_note', e.target.value)}
                  />
                </CoordinationField>
              </div>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <CoordinationInfo label="NCC sản xuất thực tế">{line.actual_supplier_name}</CoordinationInfo>
                <CoordinationInfo label="Trạng thái đơn">{line.stage_label}</CoordinationInfo>
                <CoordinationInfo label="Ngày NCC xác nhận đủ NVL">{formatDate(line.materials_ready_date)}</CoordinationInfo>
                <CoordinationInfo label="SL đủ NVL">{formatQuantity(line.qty_materials_ready)}</CoordinationInfo>
                <CoordinationInfo label="Ngày sẵn kho NCC">{formatDate(line.supplier_ready_date)}</CoordinationInfo>
                <CoordinationInfo label="Diễn giải biến động KHSX" className="sm:col-span-2 lg:col-span-3" multiline>
                  {line.plan_note}
                </CoordinationInfo>
              </div>
            )}
          </section>

          <section className="space-y-3 border-t pt-4">
            <SectionTitle>Kế hoạch nhận hàng</SectionTitle>
            {editable ? (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <CoordinationField label="SL gửi đơn NCC" htmlFor="pcd-sent-qty">
                  <NumberInput id="pcd-sent-qty" value={form.qty_sent_to_supplier} onChange={(v) => set('qty_sent_to_supplier', v)} />
                </CoordinationField>
                <CoordinationField label="Kế hoạch ngày nhận" htmlFor="pcd-receive-date">
                  <DatePicker id="pcd-receive-date" value={form.receive_plan_date} onChange={(v) => set('receive_plan_date', v)} />
                </CoordinationField>
                <CoordinationField label="Xe + tài xế" htmlFor="pcd-vehicle">
                  <Input
                    id="pcd-vehicle"
                    maxLength={255}
                    value={form.receive_vehicle}
                    onChange={(e) => set('receive_vehicle', e.target.value)}
                  />
                </CoordinationField>
                <CoordinationField label="Số lô" htmlFor="pcd-lot">
                  <Input id="pcd-lot" maxLength={100} value={form.lot_no} onChange={(e) => set('lot_no', e.target.value)} />
                </CoordinationField>
                <CoordinationField label="Date (ngày lô)" htmlFor="pcd-lot-date">
                  <DatePicker id="pcd-lot-date" value={form.lot_date} onChange={(v) => set('lot_date', v)} />
                </CoordinationField>
                <CoordinationField label="Phiếu xuất kho" htmlFor="pcd-stock-out">
                  <Input
                    id="pcd-stock-out"
                    maxLength={100}
                    value={form.stock_out_no}
                    onChange={(e) => set('stock_out_no', e.target.value)}
                  />
                </CoordinationField>
                <CoordinationField label="Trạng thái HĐ nhận hàng" htmlFor="pcd-invoice">
                  <CodeSelect
                    id="pcd-invoice"
                    value={form.invoice_status}
                    options={RECEIPT_INVOICE_STATUS}
                    onChange={(v) => set('invoice_status', v)}
                  />
                </CoordinationField>
                <CoordinationField label="Nguồn BTP" htmlFor="pcd-btp">
                  <CodeSelect id="pcd-btp" value={form.btp_source} options={BTP_SOURCE} onChange={(v) => set('btp_source', v)} />
                </CoordinationField>
                <CoordinationField label="Ghi chú điều phối" htmlFor="pcd-note" className="sm:col-span-2 lg:col-span-3">
                  <Textarea
                    id="pcd-note"
                    rows={2}
                    maxLength={1000}
                    value={form.coordinator_note}
                    onChange={(e) => set('coordinator_note', e.target.value)}
                  />
                </CoordinationField>
              </div>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <CoordinationInfo label="SL gửi đơn NCC">{formatQuantity(line.qty_sent_to_supplier)}</CoordinationInfo>
                <CoordinationInfo label="Kế hoạch ngày nhận">{formatDate(line.receive_plan_date)}</CoordinationInfo>
                <CoordinationInfo label="Xe + tài xế">{line.receive_vehicle}</CoordinationInfo>
                <CoordinationInfo label="Số lô">{line.lot_no}</CoordinationInfo>
                <CoordinationInfo label="Date (ngày lô)">{formatDate(line.lot_date)}</CoordinationInfo>
                <CoordinationInfo label="Phiếu xuất kho">{line.stock_out_no}</CoordinationInfo>
                <CoordinationInfo label="Trạng thái HĐ nhận hàng">{line.invoice_status_label}</CoordinationInfo>
                <CoordinationInfo label="Nguồn BTP">{line.btp_source_label}</CoordinationInfo>
                <CoordinationInfo label="Ghi chú điều phối" className="sm:col-span-2 lg:col-span-3" multiline>
                  {line.coordinator_note}
                </CoordinationInfo>
              </div>
            )}
          </section>

          <section className="space-y-3 border-t pt-4">
            <SectionTitle
              extra={
                canSaveBatches && (
                  <Button
                    type="button"
                    size="sm"
                    variant="outline"
                    onClick={() => {
                      //  Số ngày QĐ thường giống lần trước — chép sang cho đỡ gõ (khuôn popup Chi tiết dòng của đơn hàng).
                      setBatches((rows) => [...rows, { ...EMPTY_BATCH, std_days: rows.at(-1)?.std_days ?? 0 }])
                      setBatchesDirty(true)
                    }}
                  >
                    <Plus />
                    Thêm lần
                  </Button>
                )
              }
            >
              Các lần sản xuất và nhận hàng
            </SectionTitle>
            <div className="overflow-x-auto rounded-lg border">
              <table className="w-full min-w-[760px] text-sm">
                <thead className="bg-row-head text-row-head-foreground">
                  <tr className="text-left">
                    <th className="w-14 px-2.5 py-2 font-semibold">Lần</th>
                    <th className="px-2.5 py-2 font-semibold">Ngày sẵn kho NCC</th>
                    <th className="px-2.5 py-2 text-right font-semibold">SL sẵn kho</th>
                    <th className="px-2.5 py-2 font-semibold">Ngày nhận</th>
                    <th className="px-2.5 py-2 text-right font-semibold">SL đã nhận</th>
                    <th className="px-2.5 py-2 font-semibold">Ghi chú</th>
                    {canSaveBatches && <th className="w-12 px-2.5 py-2" />}
                  </tr>
                </thead>
                <tbody>
                  {batches.length === 0 && (
                    <tr>
                      <td colSpan={7} className="px-2.5 py-4 text-center text-muted-foreground">
                        Chưa có lần sản xuất nào.
                      </td>
                    </tr>
                  )}
                  {batches.map((b, i) => (
                    <tr key={b.id ?? `new-${i}`} className="border-t">
                      <td className="px-2.5 py-1.5 tabular-nums">{i + 1}</td>
                      {canSaveBatches ? (
                        <>
                          <td className="px-2.5 py-1.5">
                            <DatePicker size="sm" value={b.ready_date ?? ''} onChange={(v) => patchBatch(i, { ready_date: v || null })} />
                          </td>
                          <td className="px-2.5 py-1.5">
                            <NumberInput
                              aria-label={`SL sẵn kho lần ${i + 1}`}
                              className="text-right"
                              value={b.ready_qty}
                              onChange={(v) => patchBatch(i, { ready_qty: v })}
                            />
                          </td>
                          <td className="px-2.5 py-1.5">
                            <DatePicker
                              size="sm"
                              value={b.received_date ?? ''}
                              onChange={(v) => patchBatch(i, { received_date: v || null })}
                            />
                          </td>
                          <td className="px-2.5 py-1.5">
                            <NumberInput
                              aria-label={`SL đã nhận lần ${i + 1}`}
                              className="text-right"
                              value={b.received_qty}
                              onChange={(v) => patchBatch(i, { received_qty: v })}
                            />
                          </td>
                          <td className="px-2.5 py-1.5">
                            <Input
                              aria-label={`Ghi chú lần ${i + 1}`}
                              maxLength={255}
                              value={b.note ?? ''}
                              onChange={(e) => patchBatch(i, { note: e.target.value })}
                            />
                          </td>
                          <td className="px-2.5 py-1.5">
                            <Button
                              type="button"
                              variant="ghost"
                              size="icon"
                              aria-label={`Xóa lần ${i + 1}`}
                              onClick={() => void removeBatch(i)}
                            >
                              <Trash2 />
                            </Button>
                          </td>
                        </>
                      ) : (
                        <>
                          <td className="px-2.5 py-1.5">{formatDate(b.ready_date)}</td>
                          <td className="px-2.5 py-1.5 text-right tabular-nums">{formatQuantity(b.ready_qty) || 0}</td>
                          <td className="px-2.5 py-1.5">{formatDate(b.received_date)}</td>
                          <td className="px-2.5 py-1.5 text-right tabular-nums">{formatQuantity(b.received_qty) || 0}</td>
                          <td className="px-2.5 py-1.5">{b.note}</td>
                        </>
                      )}
                    </tr>
                  ))}
                </tbody>
                {batches.length > 0 && (
                  <tfoot>
                    <tr className="border-t font-semibold">
                      <td className="px-2.5 py-2" colSpan={2}>
                        Tổng
                      </td>
                      <td className="px-2.5 py-2 text-right tabular-nums">{formatQuantity(readyTotal) || 0}</td>
                      <td className="px-2.5 py-2" />
                      <td className={cn('px-2.5 py-2 text-right tabular-nums', receivedTotal > readyTotal && 'text-destructive')}>
                        {formatQuantity(receivedTotal) || 0}
                      </td>
                      <td className="px-2.5 py-2" colSpan={canSaveBatches ? 2 : 1} />
                    </tr>
                  </tfoot>
                )}
              </table>
            </div>
            {editable && !canSaveBatches && (
              <ReadOnlyValue>Dòng chưa nối với dòng đơn CRM nên chưa ghi được các lần sản xuất.</ReadOnlyValue>
            )}
          </section>
        </div>

        <DialogFooter className="border-t px-5 py-3">
          <Button type="button" variant="outline" disabled={busy} onClick={() => void requestClose()}>
            Đóng
          </Button>
          {editable && (
            <Button type="button" disabled={busy || !dirty} onClick={() => void save()}>
              {busy && <Loader2 className="animate-spin" />}
              Lưu
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
