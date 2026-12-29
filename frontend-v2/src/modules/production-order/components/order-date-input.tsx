import { useState, type ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { ORDER_DATE_LABEL, type OrderDateKey } from '../config/order-dates'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { DateCellInput } from './date-cell-input'
import { SaveError } from './detail-fields'
import { fieldError } from './order-action-dialogs'

/**
 * Một ô ngày mốc của đơn, tự lưu khi rời ô hoặc chọn trên lịch (plan điều 63, 68). Cùng một luật ở Thông tin chung và ở
 * timeline của popup dòng: xóa ngày gửi khi còn ngày dự kiến thì hỏi (điều 26); lưu hỏng thì giữ ngày vừa gõ và báo tại ô
 * (A1 chốt L30).
 */
export function OrderDateInput({
  order,
  field,
  onPatchDates,
  id,
  size,
}: {
  order: ProductionOrderDetail
  field: OrderDateKey
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  id?: string
  size?: 'sm'
}): ReactNode {
  //  Người dùng bấm Thôi ở hộp hỏi: dựng lại ô để chữ vừa gõ trở về ngày đang lưu.
  const [resetKey, setResetKey] = useState(0)
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')
  /** Lượt lưu vừa hỏng vì mạng, máy chủ; bấm *Thử lại* là gửi đúng lượt đó. */
  const [failed, setFailed] = useState<OrderDatesPatch | null>(null)

  const save = (patch: OrderDatesPatch) => {
    setError('')
    setFailed(null)
    void onPatchDates(patch).catch((failure: unknown) => {
      const reason = fieldError(failure, field)
      setError(reason || 'Chưa lưu được. Ngày vẫn giữ trong ô.')
      if (!reason) setFailed(patch)
    })
  }

  return (
    <>
      <DateCellInput
        key={resetKey}
        id={id}
        size={size}
        aria-label={ORDER_DATE_LABEL[field]}
        className={error ? '[&_input]:border-destructive' : undefined}
        value={order[field] ?? ''}
        onChange={(value) => {
          //  Plan điều 26: xóa ngày gửi khi còn ngày dự kiến thì hỏi BA lựa chọn, không chặn.
          if (field === 'sent_date' && !value && order.expected_date) return setAsking(true)
          save({ [field]: value || null })
        }}
      />
      <SaveError text={error} onRetry={failed ? () => save(failed) : undefined} />
      {field === 'sent_date' && (
        <ClearSentDialog
          open={asking}
          onAnswer={(choice) => {
            setAsking(false)
            if (!choice) return setResetKey((value) => value + 1)
            save(choice === 'both' ? { sent_date: null, expected_date: null } : { sent_date: null })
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
