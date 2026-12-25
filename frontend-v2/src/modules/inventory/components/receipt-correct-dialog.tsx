import { CircleAlert, Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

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
import { NumberInput } from '@/shared/ui/number-input'
import { Textarea } from '@/shared/ui/textarea'
import { formatQuantity } from '@/shared/utils/format-money'
import { RECEIVING_REASON_MAX } from '../config/receiving-options'
import { useReceivingMutations } from '../hooks/use-receiving'
import type { ReceivingItem, ReceivingReceipt, ReceivingReceiptLot } from '../types/receiving'
import { isMultiLotReceipt, lotPartLabel, lotStockQty } from '../utils/receipt-lots'
import {
  buildPackPayload,
  emptyPackEntry,
  overrideNote,
  packErrors,
  poQtyOfPack,
  sameUnit,
  type PackEntry,
} from '../utils/pack-entry'
import { PackEntryFields, usePackEntry } from './pack-entry-fields'

/** Phần quy cách của lần nhận cũ dựng lại để sửa (hợp đồng mục 7.2): số vào kho giữ khi đã lệch quy cách hay không quy cách. */
export function packEntryOfReceipt(receipt: ReceivingReceipt): PackEntry | null {
  if (!receipt.entry_unit_name || !receipt.entry_qty) return null
  const factor = receipt.entry_factor ?? null
  const typed = factor === null || Boolean(receipt.pack_diff_qty)
  return {
    packQty: receipt.entry_qty,
    unitId: null,
    unitName: receipt.entry_unit_name,
    factor,
    manualStockQty: typed ? (receipt.stock_qty ?? null) : null,
  }
}

interface ReceiptCorrectDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  receipt: ReceivingReceipt
  /** Đơn vị ĐMH của lần giao. */
  unit: string
  /** Dòng ĐMH của lần nhận: cho biết mã và đơn vị tồn để sửa theo quy cách (N5). Vắng: chỉ sửa số như cũ. */
  item?: ReceivingItem
}

/**
 * *Sửa số nhận* của một lần nhận (A1 giao 19/12, bao-CR-810): người dùng chỉ nhập số mới và lý do; máy chủ hủy phiếu cũ rồi ghi
 * lần mới cùng lần giao, kho, ngày (`POST /api/goods-receipt/receipts/{id}/correct`). Vượt hay thiếu so với kế hoạch chỉ cảnh báo.
 *
 * Lần nhận nhiều lô (thiết kế 08 mục 5): sửa số từng lô, 0 là bỏ lô đó; lô giữ nguyên số máy không đổi. Lần nhận một lô sửa một
 * ô như cũ, lô được giữ.
 */
export function ReceiptCorrectDialog({ open, onOpenChange, receipt, unit, item }: ReceiptCorrectDialogProps) {
  const { correct } = useReceivingMutations()
  const oldQty = receipt.qty ?? 0
  const [qty, setQty] = useState(oldQty)
  const multi = isMultiLotReceipt(receipt)
  //  N5 (quy đổi đợt 2): lần nhận một lô sửa được số kiện, quy cách, số vào kho. Nhiều lô sửa số từng lô (xem `lotPackMode`).
  const plan = item?.deliveries.find((d) => d.receipts.some((r) => r.doc_id === receipt.doc_id))?.unit_plan ?? item?.unit_plan
  const stockUnit = (receipt.stock_unit || plan?.stock_unit || '').trim()
  const oldPack = packEntryOfReceipt(receipt)
  const packAllowed = !multi && Boolean(item?.product_id) && Boolean(stockUnit) && !plan?.auto_factor
  const packLocked = packAllowed && Boolean(unit) && !sameUnit(unit, stockUnit)
  const [pack, setPack] = useState<PackEntry | null>(() =>
    packAllowed ? (oldPack ?? (packLocked ? { ...emptyPackEntry({ id: null, name: unit }), packQty: oldQty } : null)) : null,
  )
  const packOn = packAllowed && pack !== null
  const packData = usePackEntry(item?.product_id, pack ?? emptyPackEntry(null), packOn, item?.id ?? null)
  const poQty = packOn ? poQtyOfPack(packData.entry, packData.resolved.stockQty, unit, stockUnit) : qty
  //  N2-1 (rà lượt 2): lần nhận nhiều lô theo quy cách LUÔN sửa theo đơn vị tồn, kể cả đơn đặt theo Thùng, Bao. Ô từng lô theo
  //  Cái (đếm được, không phải 5,984 Bao), thêm ô số kiện sửa được (trả lại 1 bao nguyên). Gửi đơn vị đếm, số kiện, quy cách cũ,
  //  số vào kho bằng tổng các lô và số từng lô theo đơn vị tồn (hợp đồng mục 3): đơn ghi số kiện nguyên, kho ghi số đếm được.
  const lotPackMode = multi && oldPack !== null && Boolean(item?.product_id) && Boolean(stockUnit)
  const lotPack = usePackEntry(item?.product_id, oldPack ?? emptyPackEntry(null), lotPackMode, item?.id ?? null)
  const [lotPackQty, setLotPackQty] = useState(oldPack?.packQty ?? 0)
  const packUnchanged =
    packOn &&
    oldPack !== null &&
    poQty === oldQty &&
    packData.entry.packQty === oldPack.packQty &&
    sameUnit(packData.entry.unitName, oldPack.unitName) &&
    packData.resolved.factor === oldPack.factor &&
    packData.resolved.stockQty === (receipt.stock_qty ?? packData.resolved.stockQty)
  const parts: ReceivingReceiptLot[] = multi ? receipt.lots ?? [] : []
  const oldPartQty = (part: ReceivingReceiptLot) => (lotPackMode ? lotStockQty(receipt, part) : null) ?? part.qty ?? 0
  const [partQty, setPartQty] = useState<Record<number, number>>(() =>
    Object.fromEntries(parts.map((part) => [part.line_id, oldPartQty(part)])),
  )
  const changed = parts.filter((part) => partQty[part.line_id] !== oldPartQty(part))
  const newTotal = parts.reduce((sum, part) => sum + (partQty[part.line_id] ?? 0), 0)
  const lotUnit = lotPackMode ? stockUnit : unit
  const lotFactor = oldPack?.factor ?? null
  const lotNote =
    lotPackMode && oldPack && lotFactor
      ? overrideNote(
          { factor: lotFactor, computed: Math.round(lotPackQty * lotFactor * 1000) / 1000, stockQty: newTotal, overridden: true },
          lotPackQty,
          oldPack.unitName,
          stockUnit,
        )
      : ''
  const singleLot = !multi && receipt.lots?.[0]?.lot_no ? receipt.lots[0] : null
  const [reason, setReason] = useState('')
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)

  const errors: string[] = []
  if (multi) {
    if (parts.some((part) => !((partQty[part.line_id] ?? 0) >= 0))) errors.push('Số của lô không được âm')
    else if (lotPackMode && !(lotPackQty > 0)) errors.push(`Số ${oldPack?.unitName ?? 'kiện'} phải lớn hơn 0`)
    else if (!changed.length && (!lotPackMode || lotPackQty === oldPack?.packQty)) errors.push('Số mới bằng số đang ghi')
    else if (!(newTotal > 0)) errors.push('Tổng số mới phải lớn hơn 0; muốn bỏ cả lần nhận thì bấm Hủy lần nhận')
    else if (lotPackMode && lotPack.entry.unitId === null)
      errors.push(lotPack.isError ? 'Không tải được quy cách của lần nhận, tải lại trang' : 'Đang tải quy cách của lần nhận, thử lại')
  } else if (packOn) {
    errors.push(...packErrors(packData.entry, packData.resolved))
    if (packUnchanged) errors.push('Số mới bằng số đang ghi')
  } else if (!(qty > 0)) errors.push('Số nhận mới phải lớn hơn 0')
  else if (qty === oldQty && !oldPack) errors.push('Số mới bằng số đang ghi')
  if (!reason.trim()) errors.push('Phải ghi lý do sửa')

  const save = async () => {
    if (inFlight.current) return
    if (errors.length) {
      setShowErrors(true)
      return
    }
    inFlight.current = true
    try {
      const result = await correct.mutateAsync(
        multi
          ? {
              docId: receipt.doc_id,
              lots: changed.map((part) => ({ line_id: part.line_id, qty: partQty[part.line_id] ?? 0 })),
              reason: reason.trim(),
              ...(lotPackMode && lotPack.entry.unitId
                ? { entry_unit_id: lotPack.entry.unitId, entry_qty: lotPackQty, entry_factor: lotFactor, stock_qty: newTotal }
                : {}),
            }
          : packOn
            ? { docId: receipt.doc_id, qty: poQty, ...(buildPackPayload(packData.entry, packData.resolved) ?? {}), reason: reason.trim() }
            : //  Lần cũ theo quy cách mà nay nhập thẳng: gửi hẳn null để máy bỏ quy cách (hợp đồng mục 3).
              { docId: receipt.doc_id, qty, reason: reason.trim(), ...(oldPack ? { entry_unit_id: null } : {}) },
      )
      const notes = [...result.warnings, ...result.sync_errors]
      if (notes.length) toast.warning(`Đã sửa số nhận. ${notes.join('. ')}`)
      else toast.success(`Đã sửa số nhận, phiếu mới ${result.doc_no}`)
      onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung (kể cả ca *đã hủy lần cũ nhưng chưa ghi được số mới*); màn đã nạp lại.
    } finally {
      inFlight.current = false
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng" className={packOn ? 'sm:max-w-2xl' : undefined}>
        <DialogHeader>
          <DialogTitle>Sửa số nhận {receipt.doc_no}</DialogTitle>
          <DialogDescription>
            Đang ghi {formatQuantity(oldQty)} {unit}
            {oldPack ? ` (${formatQuantity(oldPack.packQty)} ${oldPack.unitName}, vào kho ${formatQuantity(receipt.stock_qty ?? 0)} ${stockUnit})` : ''}
            {singleLot ? `, ${lotPartLabel(singleLot)}` : ''}. Máy hủy phiếu này rồi ghi lần nhận mới cùng kho, cùng ngày với số mới
            {multi ? ', số từng lô như bảng dưới' : ''}; đơn mua hàng tự cập nhật theo.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          {multi ? (
            <div className="space-y-2">
              {lotPackMode && oldPack && (
                <div className="flex flex-wrap items-center gap-3">
                  <Label htmlFor="receipt-correct-pack-qty">Số {oldPack.unitName}</Label>
                  <NumberInput id="receipt-correct-pack-qty" className="h-8 w-32" value={lotPackQty} onChange={setLotPackQty} />
                  <span className="text-xs text-muted-foreground">
                    {lotFactor ? `Quy cách 1 ${oldPack.unitName} = ${formatQuantity(lotFactor)} ${stockUnit}` : 'Không có quy cách'}
                  </span>
                </div>
              )}
              <div className="text-sm font-medium">Số mới từng lô ({lotUnit || 'đơn vị ĐMH'})</div>
              <ul className="divide-y rounded-md border">
                {parts.map((part) => (
                  <li key={part.line_id} className="flex flex-wrap items-center gap-x-3 gap-y-1 px-3 py-2 text-sm">
                    <Label htmlFor={`receipt-correct-lot-${part.line_id}`} className="min-w-0 flex-1 font-normal">
                      {lotPartLabel(part)}
                      <span className="ml-2 text-xs text-muted-foreground">đang ghi {formatQuantity(oldPartQty(part))}</span>
                    </Label>
                    <NumberInput
                      id={`receipt-correct-lot-${part.line_id}`}
                      className="h-8 w-32"
                      value={partQty[part.line_id] ?? 0}
                      onChange={(value) => setPartQty((current) => ({ ...current, [part.line_id]: value }))}
                    />
                  </li>
                ))}
              </ul>
              <p className="text-xs text-muted-foreground">
                {lotPackMode
                  ? `Ghi 0 là bỏ lô đó. Tổng vào kho mới ${formatQuantity(newTotal)} ${stockUnit}.`
                  : `Ghi 0 là bỏ lô đó. Tổng mới ${formatQuantity(newTotal)} ${unit}.`}
              </p>
              {lotNote && <p className="text-xs text-warning">{lotNote}</p>}
            </div>
          ) : packOn ? (
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <Label className="font-medium">Nhập theo quy cách</Label>
                {!packLocked && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setQty(packData.resolved.stockQty)
                      setPack(null)
                    }}
                  >
                    Nhập thẳng số {stockUnit}
                  </Button>
                )}
              </div>
              <PackEntryFields
                data={packData}
                onChange={setPack}
                stockUnit={stockUnit}
                lockedUnit={packLocked && packData.unit !== null}
                idPrefix="receipt-correct"
                showErrors={showErrors}
              />
            </div>
          ) : (
            <div className="space-y-1.5">
              <Label htmlFor="receipt-correct-qty">Số nhận mới ({unit || 'đơn vị ĐMH'})</Label>
              <NumberInput id="receipt-correct-qty" value={qty} onChange={setQty} />
              {packAllowed && (
                <Button
                  type="button"
                  variant="link"
                  size="sm"
                  className="h-auto px-0"
                  onClick={() => setPack(oldPack ?? emptyPackEntry(null, qty))}
                >
                  Nhập theo quy cách (Thùng, Hộp, Kiện...)
                </Button>
              )}
              {oldPack && (
                <p className="text-xs text-muted-foreground">Ghi lại kiểu nhập thẳng: máy bỏ quy cách của lần nhận cũ.</p>
              )}
            </div>
          )}
          <div className="space-y-1.5">
            <Label htmlFor="receipt-correct-reason">Lý do sửa</Label>
            <Textarea
              id="receipt-correct-reason"
              maxLength={RECEIVING_REASON_MAX}
              value={reason}
              onChange={(event) => setReason(event.target.value)}
            />
          </div>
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
          <Button type="button" disabled={correct.isPending} onClick={() => void save()}>
            {correct.isPending && <Loader2 className="size-4 animate-spin" />}
            Sửa số nhận
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
