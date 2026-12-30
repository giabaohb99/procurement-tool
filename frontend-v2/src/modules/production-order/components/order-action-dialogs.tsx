import { Loader2 } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Select, SelectContent, SelectGroup, SelectItem, SelectLabel, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { byMenuOrder, ORDER_STATUS } from '../config/order-status'
import { useOrderStatuses, useSplitTargets } from '../hooks/use-production-orders'
import type { ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { readFieldErrors } from '../utils/order-line-draft'
import { ReasonDialog } from './reason-dialog'

/** Lỗi máy chủ trả ở một ô (400 theo ô), để hộp hiện ngay tại ô; không có thì trả rỗng. */
export function fieldError(error: unknown, field: string): string {
  return readFieldErrors(error).find((item) => item.field === field)?.message ?? ''
}

const NEW_ORDER = 'new'

interface SplitDialogProps {
  order: ProductionOrderDetail
  open: boolean
  pending: boolean
  onOpenChange: (open: boolean) => void
  onSplit: (lineIds: number[], targetId: number | null) => Promise<unknown>
}

/**
 * M12 *Tách đơn*: tick các dòng chuyển đi, chọn đơn mới cùng nơi gia công hoặc một đơn nháp cùng nơi. Chưa tick dòng
 * nào hoặc tick hết thì báo ngay trong hộp (đơn gốc phải giữ ít nhất một dòng).
 */
export function SplitOrderDialog({ order, open, pending, onOpenChange, onSplit }: SplitDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Tách đơn {order.code}</DialogTitle>
          <DialogDescription>
            Dòng chuyển đi mang theo thông tin các bộ phận đã ghi. Đơn gốc giữ phiên duyệt đang chạy. Đơn mới duyệt lại từ
            đầu và vẫn gắn cùng yêu cầu.
          </DialogDescription>
        </DialogHeader>
        {open && <SplitBody order={order} pending={pending} onCancel={() => onOpenChange(false)} onSplit={onSplit} />}
      </DialogContent>
    </Dialog>
  )
}

function SplitBody({
  order,
  pending,
  onCancel,
  onSplit,
}: Pick<SplitDialogProps, 'order' | 'pending' | 'onSplit'> & { onCancel: () => void }) {
  const [picked, setPicked] = useState<ReadonlySet<number>>(new Set())
  const [target, setTarget] = useState(NEW_ORDER)
  const [error, setError] = useState('')
  const { data: targets = [] } = useSplitTargets(order.id, true)

  const toggle = (lineId: number, checked: boolean) => {
    setPicked((current) => {
      const next = new Set(current)
      if (checked) next.add(lineId)
      else next.delete(lineId)
      return next
    })
    setError('')
  }

  const submit = async () => {
    if (picked.size === 0) return setError('Chọn ít nhất một dòng')
    if (picked.size === order.lines.length) return setError('Phải để lại ít nhất một dòng ở đơn gốc')
    try {
      await onSplit([...picked], target === NEW_ORDER ? null : Number(target))
    } catch (failure) {
      setError(fieldError(failure, 'line_ids') || fieldError(failure, 'target_order_id'))
    }
  }

  return (
    <>
      <div className="overflow-x-auto rounded-md border">
        <table className="w-full text-sm">
          <thead className="bg-muted/50 text-left text-xs text-muted-foreground">
            <tr>
              <th className="w-10 px-3 py-2" />
              <th className="px-3 py-2">Mã hàng</th>
              <th className="px-3 py-2 text-right">Số đặt</th>
              <th className="px-3 py-2">Từ yêu cầu</th>
            </tr>
          </thead>
          <tbody>
            {order.lines.map((line) => (
              <tr key={line.id} className="border-t">
                <td className="px-3 py-2">
                  <Checkbox
                    aria-label={`Tách dòng ${line.product_code}`}
                    checked={picked.has(line.id)}
                    onCheckedChange={(checked) => toggle(line.id, checked === true)}
                  />
                </td>
                <td className="px-3 py-2">
                  <span className="font-semibold">{line.product_code}</span> {line.product_name}
                </td>
                <td className="px-3 py-2 text-right tabular-nums">{formatQty(line.qty_ordered)}</td>
                <td className="px-3 py-2">{line.request_code || 'không'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="space-y-1.5">
        <Label>Chuyển sang</Label>
        <Select value={target} onValueChange={setTarget}>
          <SelectTrigger className="w-full" aria-label="Chuyển sang">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={NEW_ORDER}>Đơn mới, cùng {order.processor_name}</SelectItem>
            {targets.map((item) => (
              <SelectItem key={item.id} value={String(item.id)}>
                {item.code} (nháp, {item.product_codes.join(', ')})
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      {error && (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      )}
      <DialogFooter>
        <Button type="button" variant="outline" disabled={pending} onClick={onCancel}>
          Bỏ qua
        </Button>
        <Button type="button" disabled={pending} onClick={() => void submit()}>
          {pending && <Loader2 className="size-4 animate-spin" />}
          Tách
        </Button>
      </DialogFooter>
    </>
  )
}

interface StatusDialogProps {
  order: ProductionOrderDetail
  open: boolean
  pending: boolean
  onOpenChange: (open: boolean) => void
  onSave: (status: number, reason: string) => Promise<unknown>
  onAuto: () => Promise<unknown>
}

/**
 * M12 *Đổi trạng thái*: dải luật tự động, ô chọn 18 trạng thái (nhóm đổi tay trước), *Hủy đơn* chỉ Quản lý sản xuất
 * (theo `actions.can_set_cancelled`), *Hoàn thành* không chọn tay; lý do bắt buộc. Đang đặt tay thì có *Trả về tự động*.
 */
export function ChangeStatusDialog({ order, open, pending, onOpenChange, onSave, onAuto }: StatusDialogProps) {
  const { data: statuses = [] } = useOrderStatuses(open)
  const [status, setStatus] = useState('')
  const [errors, setErrors] = useState<{ status?: string; reason?: string }>({})
  const received = order.lines.some((line) => Number(line.qty_received) > 0)
  const cancelling = Number(status) === ORDER_STATUS.CANCELLED

  const close = (next: boolean) => {
    if (!next) {
      setStatus('')
      setErrors({})
    }
    onOpenChange(next)
  }

  const save = async (reason: string) => {
    if (!status) return setErrors({ status: 'Chọn trạng thái' })
    setErrors({})
    try {
      await onSave(Number(status), reason)
      close(false)
    } catch (failure) {
      setErrors({ status: fieldError(failure, 'status'), reason: fieldError(failure, 'reason') })
    }
  }

  //  Thứ tự như bản mẫu 1.1 (đổi tay trước, máy tự đặt sau); nhãn nhóm giúp biết trạng thái nào máy tự đặt.
  const sorted = byMenuOrder(statuses)
  const groups = [
    { key: 'manual', label: 'Đổi tay', rows: sorted.filter((row) => row.group === 'manual') },
    { key: 'auto', label: 'Máy thường tự đặt, chỉ chọn khi máy đặt sai', rows: sorted.filter((row) => row.group === 'auto') },
  ]

  return (
    <ReasonDialog
      open={open}
      onOpenChange={close}
      title={`Đổi trạng thái ${order.code}`}
      description={
        <>
          Luật tự động lúc này cho ra: <span className="font-medium">{order.auto_status_label}</span>. Đổi tay thì máy không
          tự đè cho tới khi bấm Trả về tự động.
        </>
      }
      confirmText="Ghi"
      cancelText="Bỏ qua"
      pending={pending}
      error={errors.reason}
      extraAction={
        order.status_mode === 2 ? (
          <Button
            type="button"
            variant="outline"
            disabled={pending}
            onClick={() => void onAuto().then(() => close(false), () => undefined)}
          >
            Trả về tự động
          </Button>
        ) : undefined
      }
      onConfirm={(reason) => void save(reason)}
    >
      <div className="space-y-1.5">
        <Label>
          Trạng thái <span className="text-destructive">*</span>
        </Label>
        <Select value={status} onValueChange={(value) => (setStatus(value), setErrors({}))}>
          <SelectTrigger className="w-full" aria-label="Trạng thái mới" aria-invalid={Boolean(errors.status)}>
            <SelectValue placeholder="Chọn trạng thái" />
          </SelectTrigger>
          <SelectContent>
            {groups.map((group) => (
              <SelectGroup key={group.key}>
                <SelectLabel>{group.label}</SelectLabel>
                {group.rows.map((row) => {
                  const managerLocked = row.manager_only && !order.actions.can_set_cancelled
                  return (
                    <SelectItem key={row.code} value={String(row.code)} disabled={!row.selectable || managerLocked}>
                      {row.label}
                      {managerLocked && ' (chỉ Quản lý sản xuất)'}
                      {!row.selectable && ' (đi qua Đóng đơn)'}
                    </SelectItem>
                  )
                })}
              </SelectGroup>
            ))}
          </SelectContent>
        </Select>
        {errors.status && <p className="text-xs text-destructive">{errors.status}</p>}
        {cancelling && received && (
          <p className="text-xs text-amber-700 dark:text-amber-400">
            Đơn đã có hàng nhận về: số đã nhận vẫn tính cho yêu cầu sau khi hủy.
          </p>
        )}
      </div>
    </ReasonDialog>
  )
}

interface CloseDialogProps {
  order: ProductionOrderDetail
  open: boolean
  pending: boolean
  onOpenChange: (open: boolean) => void
  onClose: (reason: string) => Promise<unknown>
}

/**
 * Plan điều 41: đóng đơn nhận thiếu thì phần thiếu của dòng từ yêu cầu quay lại thẻ Chờ lên đơn. Hộp nói rõ số đó và
 * cách bỏ hẳn (Bỏ phần còn lại).
 */
export function closeShortText(order: ProductionOrderDetail): string {
  const back = order.lines
    .filter((line) => line.request_line_id != null)
    .reduce((total, line) => total + Math.max(0, Number(line.qty_ordered) - Number(line.qty_received)), 0)
  const head = 'Đơn chưa nhận đủ số đặt. Đóng thì trạng thái sang Hoàn thành và bỏ chế độ đặt tay.'
  return back > 0
    ? `${head} ${formatQty(back)} chưa nhận sẽ quay lại Chờ lên đơn; không cần nữa thì bấm Bỏ phần còn lại ở thẻ đó.`
    : head
}

/** M12 *Đóng đơn* khi nhận thiếu: hỏi lý do (bắt buộc). Nhận đủ thì trang đóng luôn, không mở hộp này. */
export function CloseShortDialog({ order, open, pending, onOpenChange, onClose }: CloseDialogProps) {
  const [error, setError] = useState('')
  return (
    <ReasonDialog
      open={open}
      onOpenChange={(next) => {
        if (!next) setError('')
        onOpenChange(next)
      }}
      title={`Đóng đơn ${order.code} khi nhận thiếu`}
      description={closeShortText(order)}
      label="Lý do đóng đơn"
      confirmText="Ghi"
      cancelText="Bỏ qua"
      pending={pending}
      error={error}
      onConfirm={(reason) =>
        void onClose(reason).then(
          () => onOpenChange(false),
          (failure: unknown) => setError(fieldError(failure, 'reason')),
        )
      }
    />
  )
}
