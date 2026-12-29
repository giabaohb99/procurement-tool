import { useState, type ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { ORDER_DATE_LABEL, type OrderDateKey } from '../config/order-dates'
import type { AutoSave } from '../hooks/use-auto-save'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { DateCellInput } from './date-cell-input'
import { AutoSaveError } from './detail-fields'

/**
 * Một ô ngày mốc của đơn, tự lưu khi rời ô hoặc chọn trên lịch (plan điều 63, 68). Cùng một luật ở Thông tin chung và ở
 * timeline của popup dòng: xóa ngày gửi khi còn ngày dự kiến thì hỏi (điều 26); lưu hỏng thì giữ ngày vừa gõ và báo tại ô
 * (A1 chốt L30).
 */
export function OrderDateInput({
  order,
  field,
  state,
  id,
  size,
}: {
  order: ProductionOrderDetail
  field: OrderDateKey
  /** `useAutoSave` do nơi gọi giữ, để nhãn cạnh ô cùng đổi theo. */
  state: AutoSave<OrderDatesPatch>
  id?: string
  size?: 'sm'
}): ReactNode {
  //  Người dùng bấm Thôi ở hộp hỏi: dựng lại ô để chữ vừa gõ trở về ngày đang lưu.
  const [resetKey, setResetKey] = useState(0)
  const [asking, setAsking] = useState(false)
  return (
    <>
      <DateCellInput
        key={resetKey}
        id={id}
        size={size}
        aria-label={ORDER_DATE_LABEL[field]}
        className={state.failed ? '[&_input]:border-destructive' : undefined}
        value={order[field] ?? ''}
        onUnchanged={state.failed ? state.clear : undefined}
        onChange={(value) => {
          //  Plan điều 26: xóa ngày gửi khi còn ngày dự kiến thì hỏi BA lựa chọn, không chặn.
          if (field === 'sent_date' && !value && order.expected_date) return setAsking(true)
          state.save({ [field]: value || null })
        }}
      />
      <AutoSaveError state={state} />
      {field === 'sent_date' && (
        <ClearSentDialog
          open={asking}
          onAnswer={(choice) => {
            setAsking(false)
            if (!choice) return setResetKey((value) => value + 1)
            state.save(choice === 'both' ? { sent_date: null, expected_date: null } : { sent_date: null })
          }}
        />
      )}
    </>
  )
}

/**
 * Hộp hỏi khi xóa Ngày gửi đơn NCC còn Ngày dự kiến (plan điều 26): Xóa cả hai, Chỉ xóa ngày gửi (ngày dự kiến giữ,
 * màn nhắc chưa có ngày gửi đơn theo điều 38), Thôi. Esc hay bấm ra ngoài như Thôi.
 */
function ClearSentDialog({ open, onAnswer }: { open: boolean; onAnswer: (choice: 'both' | 'sent' | null) => void }) {
  return (
    <Dialog open={open} onOpenChange={(next) => !next && onAnswer(null)}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Xóa ngày gửi đơn NCC</DialogTitle>
          <DialogDescription>
            Đơn còn Ngày dự kiến NCC có hàng. Nên xóa ngày dự kiến trước; muốn giữ thì chọn Chỉ xóa ngày gửi.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onAnswer(null)}>
            Thôi
          </Button>
          <Button type="button" variant="outline" onClick={() => onAnswer('sent')}>
            Chỉ xóa ngày gửi
          </Button>
          <Button type="button" onClick={() => onAnswer('both')}>
            Xóa cả hai
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
