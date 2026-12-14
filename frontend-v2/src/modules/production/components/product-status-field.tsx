import { ArrowRight, Ban, Check, Clock, PencilLine, Send } from 'lucide-react'
import { useRef, useState } from 'react'
import { useParams } from 'react-router-dom'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { useCrudDetail } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { PRODUCT_STATUS_CHANGE_STATE_CODE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import {
  type StatusDecision,
  useDecideProductStatusChange,
  useProductStatusCatalog,
  useRequestProductStatusChange,
} from '../hooks/use-product-status'
import type { Product, ProductStatusOption as ProductStatus } from '../types/product'
import { getProductStatusTone } from '../utils/status-tone'
import { ClampText } from './clamp-text'
import { CoordinationDialog } from './coordination-dialog'
import { StatusName, type StatusLookup } from './product-status-history'

/**
 * Ô **Trạng thái hoạt động** của trang sản phẩm (kế hoạch 261207; 08/12/2026 đổi thành ô chọn như ô ĐVT sản xuất). Chọn một
 * trạng thái khác thì bật hộp xác nhận bắt buộc ghi lý do — Hủy là ô trở về trạng thái cũ, không gửi gì. Trạng thái đích có
 * cờ cần duyệt thì thành yêu cầu chờ: thanh vàng dưới ô cho người có quyền duyệt bấm **Duyệt / Yêu cầu chỉnh sửa / Hủy bỏ**
 * (hai nút sau bắt buộc ghi chú — sổ `/ui` C-06), người gửi bấm Hủy bỏ (cùng một chữ, sổ `/ui` C-07). Bị yêu cầu chỉnh sửa thì người gửi chọn lại trạng
 * thái ở ô hoặc bấm Gửi lại (lý do cũ điền sẵn để sửa).
 * Máy chủ chặn người gửi tự duyệt; nút chỉ ẩn cho đỡ bấm nhầm. Ô không đi theo biểu mẫu: nút Lưu của trang không gửi trạng thái.
 */
export function ProductStatusField() {
  const { id } = useParams()
  const { data: product } = useCrudDetail<Product>('/api/products', id)

  if (!id) {
    return (
      <div className="space-y-1.5">
        <Label>Trạng thái hoạt động</Label>
        <ReadOnlyValue>Đang hoạt động</ReadOnlyValue>
        <p className="text-xs text-muted-foreground">Mã mới luôn bắt đầu ở Đang hoạt động; đổi trạng thái sau khi tạo.</p>
      </div>
    )
  }
  if (!product) return null
  return <StatusBody product={product} />
}

function StatusBody({ product }: { product: Product }) {
  const { can } = usePermission()
  const userId = useAuthStore((s) => s.user?.id)
  const { data: statuses = [] } = useProductStatusCatalog()
  const [target, setTarget] = useState<ProductStatus | null>(null)
  const pending = product.pending_status_change
  const allowUse = product.status_allow_use ?? product.is_active
  const currentName = product.status_name || (product.is_active ? 'Đang hoạt động' : 'Ngưng sử dụng')
  const returnedToMe =
    pending?.state === PRODUCT_STATUS_CHANGE_STATE_CODE.RETURNED && pending.requested_by === userId
  const editable = can('product', 'write') && (!pending || returnedToMe)
  const tone = getProductStatusTone(product.status_code, allowUse)

  //  Trạng thái đang ngưng dùng trong danh mục không chọn mới được, nhưng trạng thái hiện tại vẫn phải hiện đúng tên.
  const options = statuses
    .filter((s) => s.is_active || s.id === product.status_id)
    .map((s) => ({ value: String(s.id), label: s.name }))
  if (product.status_id && !options.some((o) => o.value === String(product.status_id))) {
    options.unshift({ value: String(product.status_id), label: currentName })
  }

  const pick = (value: string) => {
    if (!value || value === String(product.status_id)) return
    const chosen = statuses.find((s) => String(s.id) === value)
    if (chosen) setTarget(chosen)
  }
  const resend = () => {
    const chosen = statuses.find((s) => s.id === pending?.to_status_id)
    if (chosen) setTarget(chosen)
  }

  return (
    <div className="space-y-1.5">
      <Label htmlFor="field-product-status">Trạng thái hoạt động</Label>
      {editable ? (
        <SearchSelect
          id="field-product-status"
          className={cn('font-semibold', tone)}
          value={product.status_id ? String(product.status_id) : ''}
          options={options}
          placeholder="Chọn trạng thái"
          onChange={pick}
        />
      ) : (
        <ReadOnlyValue>
          <span className={tone}>{currentName}</span>
        </ReadOnlyValue>
      )}
      {!pending && (
        <p className="text-xs text-muted-foreground">
          {allowUse ? 'Mã chọn được trên chứng từ mới.' : 'Mã không chọn được trên chứng từ mới.'}
        </p>
      )}
      {pending && (
        <PendingBar
          lookup={new Map(statuses.map((s) => [s.id, { code: s.code, allow_use: s.allow_use }]))}
          productId={product.id}
          pending={pending}
          canApprove={can('product', 'approve')}
          canDecideOwn={product.can_decide_own === true}
          userId={userId}
          onResend={resend}
        />
      )}
      {target && (
        <ChangeStatusDialog
          key={target.id}
          product={product}
          currentName={currentName}
          target={target}
          initialReason={returnedToMe ? pending?.reason ?? '' : ''}
          onClose={() => setTarget(null)}
        />
      )}
    </div>
  )
}

/** Hai nút của người duyệt cần ghi chú bắt buộc (sổ `/ui` C-06). */
const NOTE_DECISIONS: Record<'return' | 'reject', { title: string; confirm: string; label: string; destructive: boolean }> = {
  return: {
    title: 'Yêu cầu chỉnh sửa',
    confirm: 'Gửi yêu cầu chỉnh sửa',
    label: 'Nội dung cần chỉnh sửa',
    destructive: false,
  },
  reject: { title: 'Hủy bỏ yêu cầu đổi trạng thái', confirm: 'Hủy bỏ', label: 'Lý do hủy bỏ', destructive: true },
}

function PendingBar({
  lookup,
  productId,
  pending,
  canApprove,
  canDecideOwn,
  userId,
  onResend,
}: {
  lookup: StatusLookup
  productId: number
  pending: NonNullable<Product['pending_status_change']>
  canApprove: boolean
  /** Quản trị hệ thống duyệt được cả phiếu của chính mình (người chủ chốt 08/12/2026, để kiểm thử). */
  canDecideOwn: boolean
  userId: number | undefined
  onResend: () => void
}) {
  const decide = useDecideProductStatusChange(productId)
  const [noting, setNoting] = useState<'return' | 'reject' | null>(null)
  const [note, setNote] = useState('')
  const busy = useRef(false)
  const isMine = userId === pending.requested_by
  const returned = pending.state === PRODUCT_STATUS_CHANGE_STATE_CODE.RETURNED
  //  Bộ nút của người duyệt: người duyệt khác người gửi, hoặc quản trị tự duyệt phiếu của mình.
  const approver = canApprove && (!isMine || canDecideOwn)

  const run = (decision: StatusDecision, text = '') => {
    if (busy.current) return
    busy.current = true
    decide.mutate(
      { changeId: pending.id, decision, note: text },
      {
        onSettled: () => (busy.current = false),
        onSuccess: () => {
          setNoting(null)
          setNote('')
        },
      },
    )
  }
  const dialog = noting ? NOTE_DECISIONS[noting] : null

  return (
    <div className="space-y-2 rounded-md border border-amber-300 bg-amber-50 p-3 text-sm dark:border-amber-700/60 dark:bg-amber-950/30">
      <div className="flex flex-wrap items-center gap-2">
        {returned ? (
          <PencilLine className="size-4 shrink-0 text-amber-600 dark:text-amber-400" aria-hidden="true" />
        ) : (
          <Clock className="size-4 shrink-0 text-amber-600 dark:text-amber-400" aria-hidden="true" />
        )}
        <span className="font-medium">{returned ? 'Yêu cầu chỉnh sửa:' : 'Chờ duyệt:'}</span>
        <StatusName id={pending.from_status_id} name={pending.from_status_name || 'Chưa có'} lookup={lookup} muted />
        <ArrowRight className="size-3.5 text-muted-foreground" aria-hidden="true" />
        <StatusName id={pending.to_status_id} name={pending.to_status_name} lookup={lookup} />
      </div>
      <div className="text-muted-foreground">
        <p className="text-xs tabular-nums">{formatDateTime(pending.requested_at)}</p>
        <p>
          {pending.requested_by_name} · Đổi trạng thái{' '}
          <StatusName id={pending.to_status_id} name={pending.to_status_name} lookup={lookup} />
        </p>
        <ClampText prefix="Lý do: " text={pending.reason} />
      </div>
      {returned && (
        <div className="text-muted-foreground">
          <p className="text-xs tabular-nums">{formatDateTime(pending.decided_at)}</p>
          <p>
            {pending.decided_by_name} đã{' '}
            <span className="font-semibold text-amber-700 dark:text-amber-400">Yêu cầu chỉnh sửa</span>
          </p>
          <ClampText prefix="Ghi chú: " text={pending.decision_note} />
          {isMine && <p className="text-xs">Chọn lại trạng thái ở ô trên, hoặc bấm Gửi lại để sửa lý do.</p>}
        </div>
      )}
      <div className="flex flex-wrap gap-2">
        {approver && !returned && (
          <>
            <Button type="button" size="sm" disabled={decide.isPending} onClick={() => run('approve')}>
              <Check />
              Duyệt
            </Button>
            <Button type="button" size="sm" variant="outline" disabled={decide.isPending} onClick={() => setNoting('return')}>
              <PencilLine />
              Yêu cầu chỉnh sửa
            </Button>
          </>
        )}
        {approver && (
          <Button
            type="button"
            size="sm"
            variant="outline"
            className="text-destructive hover:text-destructive"
            disabled={decide.isPending}
            onClick={() => setNoting('reject')}
          >
            <Ban />
            Hủy bỏ
          </Button>
        )}
        {isMine && returned && (
          <Button type="button" size="sm" disabled={decide.isPending} onClick={onResend}>
            <Send />
            Gửi lại
          </Button>
        )}
        {isMine && !approver && (
          <Button
            type="button"
            size="sm"
            variant="outline"
            className="text-destructive hover:text-destructive"
            disabled={decide.isPending}
            onClick={() => run('cancel')}
          >
            <Ban />
            Hủy bỏ
          </Button>
        )}
      </div>
      {noting && dialog && (
        <CoordinationDialog
          open
          onOpenChange={(next) => !next && setNoting(null)}
          title={dialog.title}
          description={`${pending.from_status_name || 'Chưa có'} sang ${pending.to_status_name}. Mã giữ trạng thái "${pending.from_status_name}".`}
          dirty={note.trim() !== ''}
          pending={decide.isPending}
          confirmText={dialog.confirm}
          confirmDisabled={note.trim() === ''}
          destructive={dialog.destructive}
          onConfirm={() => run(noting, note.trim())}
        >
          <div className="space-y-1.5">
            <Label htmlFor="decision-note">
              {dialog.label} <RequiredMark hint="Bắt buộc nhập" />
            </Label>
            <Textarea id="decision-note" value={note} maxLength={500} onChange={(e) => setNote(e.target.value)} />
          </div>
        </CoordinationDialog>
      )}
    </div>
  )
}

function ChangeStatusDialog({
  product,
  currentName,
  target,
  initialReason = '',
  onClose,
}: {
  product: Product
  currentName: string
  target: ProductStatus
  /** Gửi lại sau khi bị yêu cầu chỉnh sửa: lý do cũ điền sẵn để sửa. */
  initialReason?: string
  onClose: () => void
}) {
  const request = useRequestProductStatusChange(product.id)
  const [reason, setReason] = useState(initialReason)
  const busy = useRef(false)

  const submit = () => {
    if (busy.current || !reason.trim()) return
    busy.current = true
    request.mutate(
      { to_status_id: target.id, reason: reason.trim() },
      { onSettled: () => (busy.current = false), onSuccess: onClose },
    )
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(next) => !next && onClose()}
      title={target.requires_approval ? 'Gửi duyệt đổi trạng thái' : 'Đổi trạng thái mã hàng'}
      description={`${product.code}: "${currentName}" sang "${target.name}"`}
      dirty={reason.trim() !== initialReason.trim()}
      pending={request.isPending}
      confirmText={target.requires_approval ? 'Gửi duyệt' : 'Đổi trạng thái'}
      confirmDisabled={reason.trim() === ''}
      onConfirm={submit}
    >
      <p className="flex items-center gap-2 text-sm">
        <span>{currentName}</span>
        <ArrowRight className="size-3.5 text-muted-foreground" aria-hidden="true" />
        <span className="font-semibold">{target.name}</span>
      </p>
      <p className="text-xs text-muted-foreground">
        {target.requires_approval
          ? 'Trạng thái này cần duyệt: mã giữ trạng thái cũ tới khi người có quyền duyệt bấm Duyệt.'
          : 'Đổi ngay khi bấm.'}{' '}
        {target.allow_use ? 'Mã vẫn chọn được trên chứng từ mới.' : 'Mã sẽ không chọn được trên chứng từ mới.'}
      </p>
      <div className="space-y-1.5">
        <Label htmlFor="status-reason">
          Lý do <RequiredMark hint="Bắt buộc nhập" />
        </Label>
        <Textarea
          id="status-reason"
          value={reason}
          maxLength={500}
          placeholder="Vì sao đổi trạng thái…"
          onChange={(e) => setReason(e.target.value)}
        />
      </div>
    </CoordinationDialog>
  )
}
