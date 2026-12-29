import { Check, Loader2 } from 'lucide-react'
import { useId, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { orderStatusDef } from '../config/order-status'
import { useOrderStatusOptions } from '../hooks/use-production-orders'
import type { OrderStatusOptions, ProductionOrderDetail } from '../types/production-order'
import { fieldError } from './order-action-dialogs'
import { OrderHeadLabel } from './order-head'
import { ReasonDialog } from './reason-dialog'

/** Lựa chọn đang chọn: máy tự đặt, hoặc mã một trạng thái chọn tay. */
type Picked = 'auto' | number

interface OrderStatusDialogProps {
  order: ProductionOrderDetail
  open: boolean
  pending: boolean
  onOpenChange: (open: boolean) => void
  onSave: (status: number, reason: string) => Promise<unknown>
  onAuto: () => Promise<unknown>
}

/**
 * Hộp *Đổi trạng thái* (plan điều 70, hợp đồng 6.7), mở bằng cách bấm nhãn trạng thái cạnh số đơn. *Để máy tự đặt* đứng
 * đầu; ba nhóm chọn tay kèm một câu giải thích, mặc định chỉ hiện trạng thái hợp với đơn lúc này nhưng không chặn chọn cái
 * khác. *Hủy đơn* là nút đỏ riêng ở chân hộp, chỉ Quản lý sản xuất thấy.
 */
export function OrderStatusDialog(props: OrderStatusDialogProps) {
  const { order, open, onOpenChange } = props
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        className="flex max-h-[92dvh] flex-col sm:max-w-2xl"
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus()
        }}
      >
        <DialogHeader className="shrink-0">
          <DialogTitle>Đổi trạng thái {order.code}</DialogTitle>
          <DialogDescription asChild>
            <div className="flex flex-wrap items-center gap-2">
              Đang là <OrderHeadLabel order={order} />
              {order.status_mode === 2
                ? `do ${order.manual_by_name || 'người dùng'} đặt${order.manual_at ? ` ngày ${formatDate(order.manual_at)}` : ''}`
                : 'máy tự đặt theo tiến độ'}
            </div>
          </DialogDescription>
        </DialogHeader>
        {/*  Thân tách riêng: đóng hộp là lựa chọn dở và lý do đang gõ tự mất. */}
        {open && <StatusBody {...props} />}
      </DialogContent>
    </Dialog>
  )
}

function StatusBody({ order, pending, onOpenChange, onSave, onAuto }: OrderStatusDialogProps) {
  const { data, isError, refetch } = useOrderStatusOptions(order.id)
  const current: Picked = order.status_mode === 2 ? order.status : 'auto'
  const [picked, setPicked] = useState<Picked>(current)
  const [showAll, setShowAll] = useState(false)
  const [reason, setReason] = useState(order.status_mode === 2 ? order.manual_reason : '')
  const [reasonError, setReasonError] = useState('')
  const [cancelling, setCancelling] = useState(false)
  const reasonId = useId()

  if (isError) {
    return (
      <p role="alert" className="text-sm text-destructive">
        Không tải được danh sách trạng thái.{' '}
        <button type="button" className="underline" onClick={() => void refetch()}>
          Thử lại
        </button>
      </p>
    )
  }
  if (!data) return <Skeleton className="h-64 w-full" />

  const pickedItem = data.groups.flatMap((group) => group.items).find((item) => item.code === picked)
  const pick = (next: Picked) => {
    setPicked(next)
    setReasonError('')
    //  Lý do cũ là của trạng thái đang đặt; chọn trạng thái khác mà chưa sửa gì thì không mang theo.
    if (order.status_mode === 2 && reason === order.manual_reason && next !== current) setReason('')
  }

  const save = async () => {
    if (picked !== 'auto' && pickedItem?.reason_required && !reason.trim()) return setReasonError('Cần ghi lý do')
    try {
      await (picked === 'auto' ? onAuto() : onSave(picked, reason.trim()))
      onOpenChange(false)
    } catch (failure) {
      //  Lỗi chung đã được báo; ở đây chỉ đưa câu của ô lý do về đúng ô.
      setReasonError(fieldError(failure, 'reason') || fieldError(failure, 'status'))
    }
  }

  return (
    <>
      <div role="radiogroup" aria-label="Trạng thái mới" className="-mx-6 min-h-0 flex-1 space-y-4 overflow-y-auto px-6">
        <StatusChoice
          label="Để máy tự đặt"
          hint={`Theo tiến độ hiện tại là: ${data.auto_status_label}. Máy tự đổi khi có ngày gửi, ngày dự kiến, hàng về, đóng đơn.`}
          status={data.auto_status}
          checked={picked === 'auto'}
          onPick={() => pick('auto')}
        />
        {visibleGroups(data, showAll, picked).map((group) => (
          <div key={group.code} role="group" aria-label={group.name}>
            <h3 className="mb-1.5 text-sm font-semibold">{group.name}</h3>
            <div className="grid gap-2 sm:grid-cols-2">
              {group.items.map((item) => (
                <StatusChoice
                  key={item.code}
                  label={item.label}
                  hint={item.hint}
                  status={item.code}
                  checked={picked === item.code}
                  onPick={() => pick(item.code)}
                />
              ))}
            </div>
          </div>
        ))}
        {!showAll && data.hidden_count > 0 && (
          <button type="button" className="text-sm text-primary hover:underline" onClick={() => setShowAll(true)}>
            Xem thêm {data.hidden_count} trạng thái chưa hợp với đơn lúc này
          </button>
        )}
        {picked !== 'auto' && (
          <div className="space-y-1.5">
            <Label htmlFor={reasonId}>
              Lý do{' '}
              {pickedItem?.reason_required ? (
                <span className="text-destructive">*</span>
              ) : (
                <span className="font-normal text-muted-foreground">(không bắt buộc)</span>
              )}
            </Label>
            <Textarea
              id={reasonId}
              rows={2}
              maxLength={500}
              value={reason}
              aria-invalid={Boolean(reasonError)}
              className={cn(reasonError && 'border-destructive')}
              onChange={(event) => {
                setReason(event.target.value)
                setReasonError('')
              }}
            />
            {reasonError && <p className="text-xs text-destructive">{reasonError}</p>}
          </div>
        )}
      </div>

      <DialogFooter className="shrink-0">
        {data.can_cancel && data.cancel && order.status !== data.cancel.code && (
          <Button type="button" variant="outline" className="mr-auto text-destructive" disabled={pending} onClick={() => setCancelling(true)}>
            Hủy đơn
          </Button>
        )}
        <Button type="button" variant="outline" disabled={pending} onClick={() => onOpenChange(false)}>
          Đóng
        </Button>
        <Button type="button" disabled={pending || (picked === 'auto' && current === 'auto')} onClick={() => void save()}>
          {pending && <Loader2 className="size-4 animate-spin" />}
          Lưu
        </Button>
      </DialogFooter>

      <CancelOrderDialog order={order} code={data.cancel?.code} open={cancelling} pending={pending} onOpenChange={setCancelling} onSave={onSave} onDone={() => onOpenChange(false)} />
    </>
  )
}

/** Mặc định chỉ trạng thái hợp với đơn lúc này; mục đang chọn luôn hiện, kẻo bấm xong lại không thấy đâu. */
function visibleGroups(options: OrderStatusOptions, showAll: boolean, picked: Picked): OrderStatusOptions['groups'] {
  return options.groups
    .map((group) => ({ ...group, items: group.items.filter((item) => showAll || item.suitable || item.code === picked) }))
    .filter((group) => group.items.length > 0)
}

function StatusChoice({
  label,
  hint,
  status,
  checked,
  onPick,
}: {
  label: string
  hint: string
  status: number
  checked: boolean
  onPick: () => void
}) {
  return (
    <button
      type="button"
      role="radio"
      aria-checked={checked}
      className={cn(
        'flex w-full items-start gap-2.5 rounded-md border px-3 py-2 text-left text-sm transition-colors hover:bg-muted/50',
        checked && 'border-primary bg-primary/5',
      )}
      onClick={onPick}
    >
      <span aria-hidden className={cn('mt-1 size-2.5 shrink-0 rounded-full border border-current/20', TONE_CLASS[orderStatusDef(status).tone])} />
      <span className="min-w-0 flex-1">
        <span className="block font-medium">{label}</span>
        <span className="block text-xs text-muted-foreground">{hint}</span>
      </span>
      {checked && <Check className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />}
    </button>
  )
}

function CancelOrderDialog({
  order,
  code,
  open,
  pending,
  onOpenChange,
  onSave,
  onDone,
}: {
  order: ProductionOrderDetail
  code: number | undefined
  open: boolean
  pending: boolean
  onOpenChange: (open: boolean) => void
  onSave: (status: number, reason: string) => Promise<unknown>
  onDone: () => void
}) {
  const [error, setError] = useState('')
  const received = order.lines.some((line) => Number(line.qty_received) > 0)
  return (
    <ReasonDialog
      open={open}
      onOpenChange={onOpenChange}
      title={`Hủy đơn ${order.code}`}
      description={
        received
          ? 'Đơn đã có hàng nhận về: số đã nhận vẫn tính cho yêu cầu sau khi hủy. Số chưa nhận quay lại thẻ Chờ lên đơn.'
          : 'Số chưa nhận quay lại thẻ Chờ lên đơn.'
      }
      label="Lý do hủy"
      confirmText="Hủy đơn"
      cancelText="Bỏ qua"
      destructive
      pending={pending}
      error={error}
      onConfirm={(reason) => {
        if (code === undefined) return
        setError('')
        onSave(code, reason).then(
          () => {
            onOpenChange(false)
            onDone()
          },
          (failure: unknown) => setError(fieldError(failure, 'reason')),
        )
      }}
    />
  )
}
