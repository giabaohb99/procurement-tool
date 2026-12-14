import { useState } from 'react'

import { DatePicker } from '@/shared/ui/date-picker'
import { Textarea } from '@/shared/ui/textarea'
import { outsourceOrderApi } from '../api/outsource-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { OutsourceOrder } from '../types/outsource-order'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

/**
 * *Cập nhật tiến độ*: ngày NCC xác nhận đủ NVL, ngày NCC hẹn có hàng (có ngày hẹn thì lệnh Chưa có lịch SX chuyển sang Đang SX),
 * diễn giải biến động kế hoạch. Xóa ngày = gửi `null` (máy chủ xóa ngày đó).
 */
export function OutsourceProgressDialog({ order, onClose }: { order: OutsourceOrder; onClose: () => void }) {
  const { run, busy } = useCoordinationAction()
  const [confirmedAt, setConfirmedAt] = useState(order.supplier_confirmed_at ?? '')
  const [expected, setExpected] = useState(order.expected_date ?? '')
  const [note, setNote] = useState(order.progress_note)
  const dirty =
    confirmedAt !== (order.supplier_confirmed_at ?? '') || expected !== (order.expected_date ?? '') || note !== order.progress_note

  const submit = async () => {
    const saved = await run(
      () =>
        outsourceOrderApi.progress(order.id, {
          supplier_confirmed_at: confirmedAt || null,
          expected_date: expected || null,
          progress_note: note.trim(),
        }),
      'Đã cập nhật tiến độ',
    )
    if (saved) onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title="Cập nhật tiến độ NCC"
      dirty={dirty}
      pending={busy}
      confirmText="Lưu tiến độ"
      confirmDisabled={!dirty}
      onConfirm={() => void submit()}
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationField label="NCC xác nhận đủ NVL" htmlFor="opd-confirmed">
          <DatePicker id="opd-confirmed" value={confirmedAt} clearable onChange={setConfirmedAt} />
        </CoordinationField>
        <CoordinationField label="NCC hẹn có hàng" htmlFor="opd-expected">
          <DatePicker id="opd-expected" value={expected} clearable onChange={setExpected} />
        </CoordinationField>
        <CoordinationField label="Diễn giải biến động" htmlFor="opd-note" className="sm:col-span-2">
          <Textarea id="opd-note" rows={3} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
        </CoordinationField>
      </div>
    </CoordinationDialog>
  )
}
