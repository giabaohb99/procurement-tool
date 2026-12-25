import { Barcode, CircleAlert, Loader2, TriangleAlert } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { RequiredMark } from '@/shared/ui/required-mark'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { cn } from '@/shared/utils/cn'
import { readReceiptFailure } from '../api/receiving-api'
import { QC_FIELD_HINT, QC_RESULT_MAX, QC_RESULT_SUGGESTIONS } from '../config/receiving-options'
import { useItemReceiptRoute } from '../hooks/use-receipt-route'
import { useReceivingLots, useReceivingMutations } from '../hooks/use-receiving'
import type { ReceivingItem, ReceivingWarehouse } from '../types/receiving'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import { receiptConditionOptions, USABLE_BIN_LABEL } from '../utils/receipt-route'
import { receivingWarehouseLabel } from '../utils/warehouse-label'
import {
  buildLotsPayload,
  lotErrors,
  lotSearchKeyword,
  mergeLots,
  receiptSerialsPayload,
  unlotSerialError,
  type ReceiptLotRow,
} from '../utils/receipt-lots'
import { ReceiptLotsEditor } from './receipt-lots-editor'
import { SerialInputDialog } from './serial-input-dialog'
import { serialCountLabel, serialTotalError } from '../utils/serial-input'
import { SubKindBadge } from './sub-kind-badge'
import { PackEntryFields, usePackEntry } from './pack-entry-fields'
import { buildPackPayload, emptyPackEntry, packErrors, poQtyOfPack, type PackEntry } from '../utils/pack-entry'
import {
  applyReceiptRoute,
  buildReceiptPayload,
  defaultQtyOf,
  defaultReceiptTarget,
  findDefectSibling,
  findDelivery,
  NEW_DELIVERY,
  pickDefaultDeliveryKey,
  receiptWarnings,
  remainingOf,
  resolveReceiptTarget,
  resolveUnitNeed,
  todayIso,
  qcResultError,
  qcResultLength,
  validateReceipt,
  type ReceiptFormValues,
} from '../utils/receipt-form'

interface ReceiptRecordDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  poId: number
  item: ReceivingItem
  warehouses: ReceivingWarehouse[]
  /** Công ty của ĐMH: gửi kèm `receipt-route` để máy chủ kiểm kho nhận thuộc kho được giao. */
  companyId?: number | null
  /** Mã NCC của ĐMH: gợi ý lô cũ chỉ lấy lô của NCC này, đúng khóa lô của lần nhận (G1). */
  supplierCode?: string
  /** Mở từ một lần giao cụ thể; bỏ trống thì máy chọn lần giao kế hoạch còn thiếu đầu tiên. */
  initialDeliveryKey?: string
  /** Hôm nay, dạng `yyyy-mm-dd` — bài kiểm truyền ngày cố định. */
  today?: string
  /** Kho của lần nhận gần nhất của cả đơn (`lastPoReceiptWarehouseCode`): điền sẵn khi ĐMH ghi kho không chọn được. */
  poLastWarehouseCode?: string | null
}

function initialValues(
  item: ReceivingItem,
  warehouses: ReceivingWarehouse[],
  deliveryKey: string,
  today: string,
  poLastCode: string | null,
): ReceiptFormValues {
  const delivery = findDelivery(item, deliveryKey)
  const { warehouseCode, condition } = defaultReceiptTarget(item, delivery, warehouses, poLastCode)
  const target = resolveReceiptTarget(
    warehouses.find((w) => w.code === warehouseCode),
    condition,
  )
  const unit = resolveUnitNeed(item, delivery, target.ledgerWarehouse)
  return {
    deliveryKey,
    warehouseCode,
    qty: defaultQtyOf(item, delivery),
    factor: unit.suggestedFactor ?? 0,
    receiptDate: today,
    qcResult: '',
    condition,
  }
}

/** Lỗi của lần ghi vừa rồi, đã dựng thành câu để bày trong hộp. */
interface FailureView {
  errors: string[]
  warnings: string[]
  /** Hàm xác nhận chặn: phiếu nháp đã nằm lại; ghi lần nữa sẽ đẻ thêm phiếu nháp nên khóa nút *Xác nhận*. */
  draftLeft: boolean
}

function toFailureView(info: ReturnType<typeof readReceiptFailure>): FailureView {
  //  Câu lỗi của máy chủ đã chứa lý do đầu tiên; chỉ bày thêm các lý do còn lại.
  const errors = [info.message, ...info.errors.filter((text) => !info.message.includes(text))]
  if (info.blocked) {
    errors.push(
      `Phiếu nháp ${info.docNo || 'của lần nhận này'} nằm lại; sửa chỗ vướng rồi bấm Thử ghi lại sổ kho ở đầu màn, đừng ghi lại lần nhận này.`,
    )
  }
  return { errors, warnings: info.warnings, draftLeft: info.blocked }
}

/**
 * Hộp *Ghi lần nhận* (tài liệu Kho 03 mục 5.2): chọn lần giao (hoặc lần nhận ngoài kế hoạch), kho nhận (mặc định kho
 * thường, có nút gợi ý kho lỗi cùng kho tổng), số lượng theo đơn vị ĐMH, hệ số khi đơn vị ĐMH khác đơn vị tồn, ngày nhận,
 * kết quả kiểm. Bấm *Xác nhận*: kho đã bật sổ thì máy lập và xác nhận phiếu nhập; chưa bật thì cộng thẳng vào lần giao.
 *
 * Không có ô giá nào: thủ kho không thấy giá ở bất kỳ đâu (mục 6.3).
 *
 * Nơi gọi gắn `key` để mỗi lần mở là một hộp mới, không sót số gõ dở của dòng khác.
 */
export function ReceiptRecordDialog({
  open,
  onOpenChange,
  poId,
  item,
  warehouses,
  companyId = null,
  supplierCode = '',
  initialDeliveryKey,
  today = todayIso(),
  poLastWarehouseCode = null,
}: ReceiptRecordDialogProps) {
  const { record } = useReceivingMutations()
  const { can } = usePermission()
  const [values, setValues] = useState<ReceiptFormValues>(() =>
    initialValues(item, warehouses, initialDeliveryKey ?? pickDefaultDeliveryKey(item), today, poLastWarehouseCode),
  )
  //  Lô (08 mục 5): tùy chọn, trống là ghi như cũ.
  const [lots, setLots] = useState<ReceiptLotRow[]>([])
  //  Số lô vừa gõ (G1a): hỏi thêm máy chủ khi danh sách gợi ý đã chạm trần, chờ ngừng gõ 300 ms.
  const [typedLot, setTypedLot] = useState('')
  //  Seri của phần không lô (hợp đồng seri mục 2): tùy chọn, không bắt khớp số lượng.
  const [serialNos, setSerialNos] = useState<string[]>([])
  const [serialOpen, setSerialOpen] = useState(false)
  const lotKeyword = useDebouncedValue(typedLot, 300)
  //  Nhập theo quy cách (quy đổi đơn vị đợt 2, plan mục 5.2): `null` là nhập thẳng số theo đơn vị của đơn.
  const [pack, setPack] = useState<PackEntry | null>(null)
  const [showErrors, setShowErrors] = useState(false)
  const [failure, setFailure] = useState<FailureView | null>(null)
  //  `disabled={isPending}` không chặn bấm đúp (bẫy biểu mẫu thứ tư): khóa trong cùng nhịp bằng ref.
  const inFlight = useRef(false)

  const delivery = findDelivery(item, values.deliveryKey)
  const warehouse = warehouses.find((w) => w.code === values.warehouseCode)
  //  Plan 261216 mục 7 điểm 4: hệ số và cờ sổ kho theo KHO CON máy xếp, không theo cờ cũ của kho vật lý. Máy chủ xếp theo
  //  phân loại của mã (`receipt-route`); chưa có kết quả, lỗi hay thiếu quyền lập phiếu thì đoán từ `subs`.
  const routing = useItemReceiptRoute({
    siteId: warehouse?.is_site ? warehouse.id : null,
    companyId,
    productId: item.product_id ?? null,
    condition: values.condition,
    enabled: can('stock_doc', 'create'),
  })
  const target = applyReceiptRoute(
    resolveReceiptTarget(warehouse, values.condition),
    warehouse,
    routing.route,
    routing.failure,
  )
  const ledgerWarehouse = target.ledgerWarehouse
  //  Kho cũ còn nhiều ngăn dùng được (Nguyên liệu, Bao bì): ô *Vào kho con* giữ tên ngăn để biết máy chọn ngăn nào.
  const usableSubCount = (warehouse?.subs ?? []).filter((sub) => sub.sub_kind === SUB_KIND.USABLE).length
  const unit = resolveUnitNeed(item, delivery, ledgerWarehouse)
  //  Kho chưa bật sổ (hoặc mã không quản tồn) thì máy chủ bỏ lô: không mời nhập lô ở đó.
  const lotsEnabled = !ledgerWarehouse || ledgerWarehouse.uses_stock_ledger
  const activeLots = lotsEnabled ? lots : []
  //  Nút *Nhập theo quy cách*: chỉ ở kho đã bật sổ (N14), mã có đơn vị tồn, không phải cặp đổi bằng hệ số chung (Kg, Gram).
  const packAllowed =
    Boolean(ledgerWarehouse?.uses_stock_ledger) && Boolean(item.product_id) && Boolean(unit.stockUnit) && unit.autoFactor === null
  //  Đơn đặt theo Thùng (đơn vị khác đơn vị tồn): mở sẵn và phải đếm theo đúng đơn vị của đơn (plan mục 5.5).
  const packLocked = packAllowed && unit.needsFactor
  const packOn = packAllowed && (packLocked || pack !== null)
  const packDraft = pack ?? { ...emptyPackEntry({ id: null, name: unit.poUnit }), packQty: values.qty }
  const packData = usePackEntry(item.product_id, packDraft, packOn, item.id)
  //  Số ghi về đơn theo đơn vị của đơn (hợp đồng mục 2): đơn theo Thùng thì số kiện, đơn theo đơn vị tồn thì số vào kho.
  const poQty = packOn
    ? poQtyOfPack(packData.entry, packData.resolved.stockQty, unit.poUnit, unit.stockUnit, unit.autoFactor)
    : values.qty
  //  Lô và seri chia theo số vào kho khi nhập theo quy cách, vì số này sửa tay được.
  const lotQty = packOn ? packData.resolved.stockQty : values.qty
  const lotUnit = packOn ? unit.stockUnit : unit.poUnit
  const baseLots = useReceivingLots(item.product_id, supplierCode, activeLots.length > 0).data
  const searchKeyword = lotSearchKeyword(baseLots ?? [], lotKeyword)
  const moreLots = useReceivingLots(item.product_id, supplierCode, Boolean(searchKeyword), searchKeyword).data
  const existingLots = useMemo(
    () => mergeLots(baseLots ?? [], searchKeyword ? (moreLots ?? []) : []),
    [baseLots, moreLots, searchKeyword],
  )
  const serialError = lotsEnabled ? serialTotalError([serialNos, ...activeLots.map((row) => row.serialNos)]) : null
  const unlotError = lotsEnabled ? unlotSerialError(lotQty, serialNos, activeLots) : null
  const errors = [
    ...validateReceipt(values, unit, warehouses, today, target.error, packOn),
    ...(packOn ? packErrors(packData.entry, packData.resolved) : []),
    ...lotErrors(activeLots, lotQty, lotUnit),
    ...(serialError ? [serialError] : []),
    ...(unlotError ? [unlotError] : []),
  ]
  const qcError = qcResultError(values.qcResult)
  const warnings = [...receiptWarnings(item, poQty), ...(failure?.warnings ?? [])]
  const defectSibling = findDefectSibling(values.warehouseCode, warehouses)
  const selectableDeliveries = item.deliveries.filter((d) => d.can_write)
  //  ĐMH ghi kho không chọn được (chưa phải kho vật lý): ô để trống, nhắc chọn kho nhận thật.
  const unmatchedName = values.warehouseCode
    ? undefined
    : defaultReceiptTarget(item, delivery, warehouses, poLastWarehouseCode).unmatchedName

  const patch = (next: Partial<ReceiptFormValues>) => setValues((current) => ({ ...current, ...next }))

  const changeDelivery = (deliveryKey: string) => {
    const nextDelivery = findDelivery(item, deliveryKey)
    const picked = defaultReceiptTarget(item, nextDelivery, warehouses, poLastWarehouseCode)
    //  Lần giao mới không gợi ý được kho (ĐMH ghi kho không chọn được): giữ kho người nhận đã chọn, không xóa trắng.
    const warehouseCode = picked.warehouseCode || values.warehouseCode
    const condition = picked.warehouseCode ? picked.condition : values.condition
    const nextTarget = resolveReceiptTarget(
      warehouses.find((w) => w.code === warehouseCode),
      condition,
    )
    const nextUnit = resolveUnitNeed(item, nextDelivery, nextTarget.ledgerWarehouse)
    setPack(null)
    patch({
      deliveryKey,
      warehouseCode,
      condition,
      qty: defaultQtyOf(item, nextDelivery),
      factor: nextUnit.suggestedFactor ?? 0,
    })
  }

  const submit = async () => {
    setShowErrors(true)
    if (errors.length || inFlight.current || failure?.draftLeft) return
    inFlight.current = true
    setFailure(null)
    try {
      const result = await record.mutateAsync({
        poId,
        payload: {
          ...buildReceiptPayload(
            item,
            { ...values, qty: poQty },
            packOn ? { ...unit, needsFactor: false } : unit,
            Boolean(warehouse?.is_site),
          ),
          ...(packOn ? (buildPackPayload(packData.entry, packData.resolved) ?? {}) : {}),
          lots: buildLotsPayload(activeLots),
          serial_nos: lotsEnabled ? receiptSerialsPayload(serialNos, activeLots) : undefined,
        },
      })
      const notes = [...(result.warnings ?? []), ...(result.sync_errors ?? [])]
      const head = result.doc_no ? `Đã ghi lần nhận, phiếu ${result.doc_no}` : 'Đã ghi lần nhận'
      if (notes.length) toast.warning(`${head}. ${notes.join('. ')}`)
      else toast.success(head)
      onOpenChange(false)
    } catch (error) {
      setFailure(toFailureView(readReceiptFailure(error)))
    } finally {
      inFlight.current = false
    }
  }

  const deliveryLabel = (key: string) => {
    if (key === NEW_DELIVERY) return 'Lần nhận ngoài kế hoạch (thêm mới)'
    const d = findDelivery(item, key)
    if (!d) return ''
    const promised = d.promised_date ? `, hẹn ${formatDate(d.promised_date)}` : ''
    return `Lần ${d.delivery_no} (${d.created_source_label}) · còn thiếu ${formatQuantity(remainingOf(d))} ${d.po_unit}${promised}`
  }
  //  Lần giao gửi theo Kiện, Chuyến: nhắc lại SL gửi để đối chiếu, số nhận vẫn theo đơn vị dòng.
  const shippedText =
    delivery?.ship_unit && delivery.ship_qty > 0 && delivery.ship_unit.toLowerCase() !== unit.poUnit.toLowerCase()
      ? `Lần giao ghi ${formatQuantity(delivery.ship_qty)} ${delivery.ship_unit}.${packOn ? '' : ` Nhập số nhận theo ${unit.poUnit}.`}`
      : ''
  const openPack = () => setPack(emptyPackEntry(null, values.qty))
  //  Nút *Nhập thẳng số Chai*: quay về ô số lượng, giữ số vào kho vừa tính (đơn vị của đơn là đơn vị tồn).
  const closePack = () => {
    patch({ qty: packData.resolved.stockQty })
    setPack(null)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng" className={activeLots.length ? 'sm:max-w-4xl' : packOn ? 'sm:max-w-2xl' : 'sm:max-w-xl'}>
        <DialogHeader>
          <DialogTitle>Ghi lần nhận</DialogTitle>
          <DialogDescription>
            {item.product_code} · {item.product_name}. Đặt {formatQuantity(item.qty_order)} {item.unit}, đã nhận{' '}
            {formatQuantity(item.qty_received)}.
          </DialogDescription>
        </DialogHeader>

        <div className="grid gap-4">
          <div className="space-y-1.5">
            <Label htmlFor="receipt-delivery">Lần giao</Label>
            <Select value={values.deliveryKey} onValueChange={changeDelivery}>
              <SelectTrigger id="receipt-delivery" aria-label="Lần giao" className="w-full">
                <SelectValue>{deliveryLabel(values.deliveryKey)}</SelectValue>
              </SelectTrigger>
              <SelectContent>
                {selectableDeliveries.map((d) => (
                  <SelectItem key={d.id} value={String(d.id)}>
                    {deliveryLabel(String(d.id))}
                  </SelectItem>
                ))}
                <SelectItem value={NEW_DELIVERY}>{deliveryLabel(NEW_DELIVERY)}</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="receipt-warehouse">
              Kho nhận
              <RequiredMark hint="Bắt buộc" />
            </Label>
            <div className="flex flex-wrap items-center gap-2">
              <Select value={values.warehouseCode} onValueChange={(warehouseCode) => patch({ warehouseCode })}>
                <SelectTrigger id="receipt-warehouse" aria-label="Kho nhận" className="w-full sm:w-72">
                  <SelectValue placeholder="Chọn kho nhận" />
                </SelectTrigger>
                <SelectContent>
                  {warehouses.map((w) => (
                    <SelectItem key={w.id} value={w.code}>
                      {receivingWarehouseLabel(w)}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {defectSibling && (
                <Button type="button" variant="outline" size="sm" onClick={() => patch({ warehouseCode: defectSibling.code })}>
                  Nhận vào kho lỗi {defectSibling.code}
                </Button>
              )}
              {warehouse?.is_defect && <Badge variant="destructive">Kho lỗi</Badge>}
            </div>
            {unmatchedName && (
              <p role="alert" className="text-xs text-amber-700 dark:text-amber-400">
                ĐMH ghi kho {unmatchedName}, chưa phải kho vật lý; chọn kho nhận thật.
              </p>
            )}
            {ledgerWarehouse && !ledgerWarehouse.uses_stock_ledger && (
              <p className="text-xs text-muted-foreground">
                Kho này chưa dùng sổ kho sản xuất: số nhận cộng thẳng vào lần giao, không lập phiếu.
              </p>
            )}
          </div>

          {warehouse?.is_site && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="receipt-condition">Tình trạng hàng</Label>
                <Select value={String(values.condition)} onValueChange={(value) => patch({ condition: Number(value) })}>
                  <SelectTrigger id="receipt-condition" aria-label="Tình trạng hàng" className="w-full">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {receiptConditionOptions(values.condition).map((option) => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label className="text-muted-foreground">Vào ngăn</Label>
                <ReadOnlyValue>
                  {target.error ? (
                    <span className="text-destructive">{target.error}</span>
                  ) : routing.isFetching && !routing.route ? (
                    <span className="text-xs text-muted-foreground">Đang xếp</span>
                  ) : target.sub ? (
                    //  Demo dev 21/12 (N3): ngăn Dùng được ghi *Dùng được* như mọi ngăn (tên kho đã ở ô Kho nhận); kho cũ còn nhiều
                    //  ngăn dùng được thì giữ tên ngăn để biết máy chọn ngăn nào.
                    <SubKindBadge kind={target.sub.sub_kind}>
                      {target.sub.sub_kind === SUB_KIND.USABLE && usableSubCount <= 1 ? USABLE_BIN_LABEL : target.sub.name}
                    </SubKindBadge>
                  ) : (
                    <span className="text-xs">
                      Máy chọn theo loại hàng: {target.choices.map((sub) => sub.name).join(' hoặc ')}
                    </span>
                  )}
                </ReadOnlyValue>
                {target.notice && <p className="text-xs text-destructive">{target.notice}</p>}
              </div>
            </div>
          )}

          {packOn && (
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <Label className="font-medium">Nhập theo quy cách</Label>
                {!packLocked && (
                  <Button type="button" variant="outline" size="sm" onClick={closePack}>
                    Nhập thẳng số {unit.stockUnit}
                  </Button>
                )}
              </div>
              <PackEntryFields
                data={packData}
                onChange={setPack}
                stockUnit={unit.stockUnit}
                lockedUnit={packLocked && packData.unit !== null}
                idPrefix="receipt"
                showErrors={showErrors}
              />
              {packLocked && (
                <p className="text-xs text-muted-foreground">
                  Đơn đặt theo {unit.poUnit}: đếm theo {unit.poUnit}, đơn ghi đã nhận {formatQuantity(poQty)} {unit.poUnit}; số vào kho
                  sửa được nếu đếm thực tế lệch.
                </p>
              )}
              {shippedText && <p className="text-xs text-muted-foreground">{shippedText}</p>}
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            {!packOn && (
              <div className="space-y-1.5">
                <Label htmlFor="receipt-qty">
                  Số lượng ({unit.poUnit || 'đơn vị ĐMH'})
                  <RequiredMark hint="Bắt buộc" />
                </Label>
                <NumberInput id="receipt-qty" value={values.qty} onChange={(qty) => patch({ qty })} />
                {shippedText && <p className="text-xs text-muted-foreground">{shippedText}</p>}
                {unit.autoFactor !== null && values.qty > 0 && (
                  <p className="text-xs text-muted-foreground">
                    Sổ kho ghi {formatQuantity(values.qty * unit.autoFactor)} {unit.stockUnit}.
                  </p>
                )}
                {packAllowed && (
                  <Button type="button" variant="link" size="sm" className="h-auto px-0" onClick={openPack}>
                    Nhập theo quy cách (Thùng, Hộp, Kiện...)
                  </Button>
                )}
              </div>
            )}
            <div className="space-y-1.5">
              <Label htmlFor="receipt-date">
                Ngày nhận
                <RequiredMark hint="Bắt buộc" />
              </Label>
              <DatePicker id="receipt-date" value={values.receiptDate} onChange={(receiptDate) => patch({ receiptDate })} />
            </div>
          </div>

          {lotsEnabled && (
            <ReceiptLotsEditor
              rows={lots}
              onChange={setLots}
              qty={lotQty}
              unit={lotUnit}
              shelfLifeDays={item.shelf_life_days}
              existingLots={existingLots}
              onLotTyping={setTypedLot}
              productId={item.product_id}
            />
          )}
          {lotsEnabled && (
            <div className="flex flex-wrap items-center gap-2">
              <Button type="button" variant="outline" size="sm" onClick={() => setSerialOpen(true)}>
                <Barcode className="size-4" />
                {activeLots.length ? 'Seri phần không lô' : 'Số seri'}
              </Button>
              <span className="text-xs text-muted-foreground">
                {serialNos.length
                  ? serialCountLabel(serialNos)
                  : 'Không bắt buộc. Dán, quét hoặc gõ dải số; không cần khớp số lượng.'}
              </span>
            </div>
          )}
          {serialOpen && (
            <SerialInputDialog
              open
              onOpenChange={setSerialOpen}
              title={activeLots.length ? 'Số seri của phần không lô' : 'Số seri của lần nhận'}
              productId={item.product_id}
              value={serialNos}
              onSave={setSerialNos}
            />
          )}

          {unit.needsFactor && !packOn && (
            <div className="space-y-1.5 rounded-md border border-warning/40 bg-warning/5 p-3">
              <Label htmlFor="receipt-factor">
                Hệ số quy đổi: 1 {unit.poUnit || 'đơn vị ĐMH'} = ? {unit.stockUnit}
                <RequiredMark hint="Bắt buộc" />
              </Label>
              <div className="flex items-center gap-2">
                <NumberInput
                  id="receipt-factor"
                  className="w-40"
                  value={values.factor}
                  maxDecimals={6}
                  onChange={(factor) => patch({ factor })}
                />
                <span className="text-sm text-muted-foreground">{unit.stockUnit}</span>
              </div>
              <p className="text-xs text-muted-foreground">
                Đơn vị trên đơn mua hàng khác đơn vị tồn của mã.
                {unit.suggestedFactor ? ` Lần trước dùng hệ số ${formatQuantity(unit.suggestedFactor)}.` : ''}
                {values.qty > 0 && values.factor > 0
                  ? ` Sổ kho ghi ${formatQuantity(values.qty * values.factor)} ${unit.stockUnit}.`
                  : ''}
              </p>
            </div>
          )}

          <div className="space-y-1.5">
            <Label htmlFor="receipt-qc">Kiểm lúc giao</Label>
            <div className="flex flex-wrap items-center gap-2">
              {QC_RESULT_SUGGESTIONS.map((text) => (
                <Button
                  key={text}
                  type="button"
                  size="sm"
                  variant={values.qcResult === text ? 'default' : 'outline'}
                  onClick={() => patch({ qcResult: values.qcResult === text ? '' : text })}
                >
                  {text}
                </Button>
              ))}
              <Input
                id="receipt-qc"
                className="min-w-40 flex-1"
                placeholder="Hoặc ghi ngắn"
                value={values.qcResult}
                aria-invalid={qcError ? true : undefined}
                aria-describedby="receipt-qc-count"
                onChange={(event) => patch({ qcResult: event.target.value })}
              />
            </div>
            {/*  L10: báo trần ngay tại ô, không cắt im lặng. */}
            <p id="receipt-qc-count" className={cn('text-xs', qcError ? 'text-destructive' : 'text-muted-foreground')}>
              {qcError ?? `${qcResultLength(values.qcResult)}/${QC_RESULT_MAX} ký tự`}
            </p>
            <p className="text-xs text-muted-foreground">{QC_FIELD_HINT}</p>
          </div>

          {warnings.length > 0 && (
            <ul className="space-y-1 text-sm text-warning">
              {warnings.map((text) => (
                <li key={text} className="flex gap-2">
                  <TriangleAlert className="mt-0.5 size-4 shrink-0" />
                  <span>{text}</span>
                </li>
              ))}
            </ul>
          )}
          {((showErrors && errors.length > 0) || failure) && (
            <ul
              role="alert"
              className="space-y-1.5 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {(showErrors ? errors : []).concat(failure?.errors ?? []).map((text) => (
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
          <Button type="button" disabled={record.isPending || failure?.draftLeft} onClick={() => void submit()}>
            {record.isPending && <Loader2 className="size-4 animate-spin" />}
            Xác nhận
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
