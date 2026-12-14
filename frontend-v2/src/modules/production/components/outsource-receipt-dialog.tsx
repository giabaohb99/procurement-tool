import { useQueryClient } from '@tanstack/react-query'
import { AlertTriangle } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { Checkbox } from '@/shared/ui/checkbox'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Textarea } from '@/shared/ui/textarea'
import { formatQuantity } from '@/shared/utils/format-money'
import { outsourceOrderApi } from '../api/outsource-order-api'
import type { OutsourceOrder } from '../types/outsource-order'
import { isToleranceConflict } from '../utils/api-error'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

const today = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Ho_Chi_Minh' })

/**
 * *NCC báo có hàng* (phiếu thống kê sản lượng của MISA): ngày báo, SL, lô, NSX, HSD, ghi chú. Mỗi lần báo cộng dồn SL đã SX và
 * trừ vật tư tại kho NCC theo định mức. Tổng vượt dung sai thì máy chủ trả 409: hộp hiện đúng câu đó cùng ô *Kinh doanh đồng ý
 * nhận dư*, tick rồi bấm lại để gửi kèm `accept_over`. Lỗi khác (kho NCC thiếu vật tư…) chỉ báo, không mở ô nhận dư.
 */
export function OutsourceReceiptDialog({ order, onClose }: { order: OutsourceOrder; onClose: () => void }) {
  const qc = useQueryClient()
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const [reportDate, setReportDate] = useState(today())
  const [qty, setQty] = useState(0)
  const [lotNo, setLotNo] = useState('')
  const [mfgDate, setMfgDate] = useState('')
  const [expiryDate, setExpiryDate] = useState('')
  const [note, setNote] = useState('')
  const [overMessage, setOverMessage] = useState('')
  const [acceptOver, setAcceptOver] = useState(false)
  const dirty = qty > 0 || !!lotNo || !!mfgDate || !!expiryDate || !!note
  const remaining = Math.max(order.qty - order.qty_produced, 0)
  const carton = order.carton_qty > 0 && qty > 0 ? qty / order.carton_qty : null

  const submit = async () => {
    if (busyRef.current) return
    busyRef.current = true
    setBusy(true)
    try {
      await outsourceOrderApi.recordReceipt(order.id, {
        report_date: reportDate,
        qty,
        lot_no: lotNo.trim(),
        mfg_date: mfgDate || null,
        expiry_date: expiryDate || null,
        note: note.trim(),
        accept_over: acceptOver,
      })
      void qc.invalidateQueries({ queryKey: queryKeys.coordination.all })
      void qc.invalidateQueries({ queryKey: ['audit-logs'] })
      toast.success(`Đã ghi NCC báo có hàng ${formatQuantity(qty)} ${order.unit}`.trim())
      onClose()
    } catch (error) {
      if (isToleranceConflict(error)) {
        setOverMessage(extractErrorMessage(error))
        setAcceptOver(false)
      } else {
        //  Lời gọi này tắt toast tự động (`_silent`) nên lỗi khác phải tự báo.
        toast.error(extractErrorMessage(error))
      }
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title="NCC báo có hàng"
      description={`Lệnh ${order.code}: đã SX ${formatQuantity(order.qty_produced)}/${formatQuantity(order.qty)} ${order.unit}, còn ${formatQuantity(remaining)}. Dung sai ${order.tolerance_pct ?? 5}%.`}
      dirty={dirty}
      pending={busy}
      confirmText={overMessage ? 'Ghi nhận dư' : 'Ghi báo có hàng'}
      confirmDisabled={!(qty > 0) || !reportDate || (!!overMessage && !acceptOver)}
      onConfirm={() => void submit()}
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationField label="Ngày NCC báo" htmlFor="ord-date" required>
          <DatePicker id="ord-date" value={reportDate} clearable={false} onChange={(v) => setReportDate(v || today())} />
        </CoordinationField>
        <CoordinationField
          label={`SL có hàng${order.unit ? ` (${order.unit})` : ''}`}
          htmlFor="ord-qty"
          required
          hint={carton != null ? `≈ ${formatQuantity(carton)} thùng (quy cách ${order.carton_qty}/thùng)` : undefined}
        >
          <NumberInput
            id="ord-qty"
            value={qty}
            onChange={(v) => {
              setQty(v)
              //  Đổi SL thì câu vượt dung sai cũ không còn đúng — gửi lại để máy chủ so với số mới.
              setOverMessage('')
              setAcceptOver(false)
            }}
          />
        </CoordinationField>
        <CoordinationField label="Số lô" htmlFor="ord-lot">
          <Input id="ord-lot" maxLength={50} value={lotNo} onChange={(e) => setLotNo(e.target.value)} />
        </CoordinationField>
        <div />
        <CoordinationField label="Ngày sản xuất (NSX)" htmlFor="ord-mfg">
          <DatePicker id="ord-mfg" value={mfgDate} clearable onChange={setMfgDate} />
        </CoordinationField>
        <CoordinationField label="Hạn sử dụng (HSD)" htmlFor="ord-exp">
          <DatePicker id="ord-exp" value={expiryDate} clearable onChange={setExpiryDate} />
        </CoordinationField>
        <CoordinationField label="Ghi chú" htmlFor="ord-note" className="sm:col-span-2">
          <Textarea id="ord-note" rows={2} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
        </CoordinationField>
      </div>
      {overMessage && (
        <div role="alert" className="space-y-2 rounded-md border border-warning/50 bg-warning/5 p-3 text-sm">
          <p className="flex items-start gap-2">
            <AlertTriangle className="mt-0.5 size-4 shrink-0 text-warning" />
            {overMessage}
          </p>
          <div className="flex items-center gap-2">
            <Checkbox id="ord-accept-over" checked={acceptOver} onCheckedChange={(v) => setAcceptOver(v === true)} />
            <Label htmlFor="ord-accept-over" className="font-normal">
              Kinh doanh đồng ý nhận dư
            </Label>
          </div>
        </div>
      )}
    </CoordinationDialog>
  )
}
