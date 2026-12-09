import { Ban, Check, Stamp, Undo2, XCircle } from 'lucide-react'
import { useState } from 'react'

import { useApprovalAction, useMyTasks } from '@/modules/approval/hooks/use-approvals'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import {
  useApproveSealRequest,
  useCancelSealRequest,
  useCompleteSealRequest,
  useRejectClerkSealRequest,
  useRejectSealRequest,
  useReturnClerkSealRequest,
  useReturnSealRequest,
} from '../hooks/use-seal-requests'
import { SEAL_OUTLINE_BTN } from '../utils/action-button-class'
import { SEAL_STATUS, type SealRequest } from '../types/seal-request'
import { SealApproveDialog } from './seal-approve-dialog'
import { SealReasonDialog } from './seal-reason-dialog'

/** Lý do Từ chối / Yêu cầu chỉnh sửa tối thiểu — khớp `DECISION_REASON_MIN_LENGTH` ở backend. */
const DECISION_REASON_MIN_LENGTH = 10

/** Loại dialog lý do đang mở (mỗi loại một hành động khác nhau). */
type ReasonKind = 'return' | 'reject' | 'returnClerk' | 'rejectClerk' | 'cancel' | null

/**
 * Cụm nút chuyển trạng thái phiếu đóng dấu, bày THEO VAI TRÒ + trạng thái:
 *
 * - Người được giao duyệt, phiếu Chờ duyệt → Duyệt · Yêu cầu chỉnh sửa · Từ chối.
 *   Luồng NHIỀU BƯỚC: người đang giữ việc treo của bộ máy trên phiếu này (kể cả người
 *   được ủy quyền), bấm là gọi bộ máy duyệt. Đường MỘT BƯỚC cũ: TBP được chọn trên
 *   phiếu (`is_designated_approver`), bấm là gọi ba đường cũ. (duoc-CR-806 — trước đó
 *   ai có quyền `approve` cũng thấy nút, và luồng nhiều bước phải bấm "Xử lý duyệt" ở
 *   thẻ bên phải.)
 * - Người yêu cầu → Hủy yêu cầu (`can_cancel`, lý do bắt buộc).
 * - Văn thư (quyền `write`), phiếu Đã duyệt → Hoàn thành đóng dấu · Yêu cầu chỉnh
 *   sửa · Từ chối.
 *
 * Backend mới là chốt chặn thật; ở đây chỉ ẩn/hiện.
 */
export function SealWorkflowActions({ request }: { request: SealRequest }) {
  const [reasonKind, setReasonKind] = useState<ReasonKind>(null)
  const [approveOpen, setApproveOpen] = useState(false)

  const approve = useApproveSealRequest()
  const returnEdit = useReturnSealRequest()
  const reject = useRejectSealRequest()
  const complete = useCompleteSealRequest()
  const returnClerk = useReturnClerkSealRequest()
  const rejectClerk = useRejectClerkSealRequest()
  const cancel = useCancelSealRequest()
  //  Bộ máy duyệt nhiều bước: tìm việc ĐANG TREO của tôi trên phiếu này.
  const { data: myTasks } = useMyTasks(undefined, Boolean(request.approval_running))
  const engineTask = request.approval_running
    ? (myTasks?.items ?? []).find((t) => t.entity === 'seal_request' && t.entity_id === request.id)
    : undefined
  const engineAction = useApprovalAction(request.approval_instance_id ?? 0, 'seal_request')

  const id = request.id
  //  Tiêu đề hộp thoại lấy MỤC ĐÍCH (lùi về mã phiếu nếu trống) thay cho mã.
  const subject = request.purpose || request.code
  const busy =
    approve.isPending ||
    returnEdit.isPending ||
    reject.isPending ||
    complete.isPending ||
    returnClerk.isPending ||
    rejectClerk.isPending ||
    cancel.isPending ||
    engineAction.isPending

  const isPending = request.status === SEAL_STATUS.pending
  const isApproved = request.status === SEAL_STATUS.approved
  const viaEngine = Boolean(engineTask)
  const showApprove =
    isPending && (viaEngine || (!request.approval_running && Boolean(request.is_designated_approver)))
  const showCancel = Boolean(request.can_cancel)

  //  Một chỗ rẽ hai đường: bộ máy nhiều bước hay ba đường cũ của cổng-1.
  function decide(kind: 'approve' | 'return' | 'reject', reason: string, done: () => void) {
    if (viaEngine) {
      engineAction.mutate({ kind, text: reason }, { onSuccess: done })
      return
    }
    if (kind === 'approve') approve.mutate({ id }, { onSuccess: done })
    else if (kind === 'return') returnEdit.mutate({ id, reason }, { onSuccess: done })
    else reject.mutate({ id, reason }, { onSuccess: done })
  }
  //  CỔNG-2 chỉ hiện với VĂN THƯ được phân công (backend trả `can_stamp`) — không
  //  theo `write` chung, vì mọi nhân sự đều có write phạm vi own.
  const showClerk = Boolean(request.can_stamp) && isApproved

  return (
    <>
      {/* Trưởng bộ phận — phiếu Chờ duyệt */}
      {showApprove && (
        <>
          {/*  Duyệt phải qua hộp thoại xác nhận: bắt buộc tick "đã xem & hiểu" mới duyệt được. */}
          <Button onClick={() => setApproveOpen(true)} disabled={busy}>
            <Check className="size-4" />
            Duyệt
          </Button>
          <Button
            variant="outline"
            className={SEAL_OUTLINE_BTN}
            onClick={() => setReasonKind('return')}
            disabled={busy}
          >
            <Undo2 className="size-4" />
            Yêu cầu chỉnh sửa
          </Button>
          {/*  ⚠️ Từ chối là nút VIỀN chữ đỏ, KHÔNG phải nút đỏ đặc (đổi
              22/09/2026). Đỏ đặc là mảng màu nặng nhất dải nút, đặt cạnh nút
              Duyệt thì mắt rơi vào Từ chối trước — trong khi duyệt mới là lối
              đi thường ngày. Đỏ ở đây để CẢNH BÁO, không phải để mời bấm; câu
              xác nhận trong hộp thoại mới là chốt chặn thật. */}
          <Button
            variant="outline"
            onClick={() => setReasonKind('reject')}
            disabled={busy}
            className={cn(
              SEAL_OUTLINE_BTN,
              'text-destructive hover:bg-destructive/10 hover:text-destructive',
            )}
          >
            <Ban className="size-4" />
            Từ chối
          </Button>
        </>
      )}

      {/* Người yêu cầu — tự hủy phiếu (cùng luật viền chữ đỏ như Từ chối) */}
      {showCancel && (
        <Button
          variant="outline"
          onClick={() => setReasonKind('cancel')}
          disabled={busy}
          className={cn(
            SEAL_OUTLINE_BTN,
            'text-destructive hover:bg-destructive/10 hover:text-destructive',
          )}
        >
          <XCircle className="size-4" />
          Hủy yêu cầu
        </Button>
      )}

      {/* Văn thư — phiếu Đã duyệt (chờ đóng dấu) */}
      {showClerk && (
        <>
          {/*  Hoàn thành đóng dấu chạy THẲNG khi bấm — không popup, không cần ghi chú. */}
          <Button onClick={() => complete.mutate({ id, note: '' })} disabled={busy}>
            <Stamp className="size-4" />
            Hoàn thành đóng dấu
          </Button>
          <Button
            variant="outline"
            className={SEAL_OUTLINE_BTN}
            onClick={() => setReasonKind('returnClerk')}
            disabled={busy}
          >
            <Undo2 className="size-4" />
            Yêu cầu chỉnh sửa
          </Button>
          {/* Cùng luật với cổng-1: viền chữ đỏ, không đỏ đặc. */}
          <Button
            variant="outline"
            onClick={() => setReasonKind('rejectClerk')}
            disabled={busy}
            className={cn(
              SEAL_OUTLINE_BTN,
              'text-destructive hover:bg-destructive/10 hover:text-destructive',
            )}
          >
            <Ban className="size-4" />
            Từ chối
          </Button>
        </>
      )}

      {/* --- Dialog lý do (dùng chung 4 hành động lùi/chặn) --- */}
      {reasonKind === 'return' && (
        <SealReasonDialog
          title="Yêu cầu chỉnh sửa"
          subject={subject}
          code={request.code}
          description="Trả phiếu về người tạo để sửa rồi gửi lại."
          label="Lý do yêu cầu chỉnh sửa"
          placeholder="Nhập lý do yêu cầu chỉnh sửa (bắt buộc, tối thiểu 10 ký tự)"
          confirmLabel="Xác nhận"
          minLength={DECISION_REASON_MIN_LENGTH}
          pending={returnEdit.isPending || engineAction.isPending}
          onConfirm={(reason) => decide('return', reason, () => setReasonKind(null))}
          onClose={() => setReasonKind(null)}
        />
      )}
      {reasonKind === 'reject' && (
        <SealReasonDialog
          title="Từ chối yêu cầu đóng dấu"
          subject={subject}
          code={request.code}
          description="Phiếu bị khóa, không đi tiếp luồng."
          label="Lý do từ chối"
          placeholder="Nhập lý do từ chối (bắt buộc, tối thiểu 10 ký tự)"
          confirmLabel="Xác nhận"
          minLength={DECISION_REASON_MIN_LENGTH}
          destructive
          pending={reject.isPending || engineAction.isPending}
          onConfirm={(reason) => decide('reject', reason, () => setReasonKind(null))}
          onClose={() => setReasonKind(null)}
        />
      )}
      {reasonKind === 'returnClerk' && (
        <SealReasonDialog
          title="Yêu cầu chỉnh sửa"
          subject={subject}
          code={request.code}
          description="Trả phiếu về người tạo để sửa rồi gửi lại."
          label="Lý do yêu cầu chỉnh sửa"
          placeholder="Nhập lý do yêu cầu chỉnh sửa (bắt buộc, tối thiểu 10 ký tự)"
          confirmLabel="Xác nhận"
          minLength={DECISION_REASON_MIN_LENGTH}
          pending={returnClerk.isPending}
          onConfirm={(reason) => returnClerk.mutate({ id, reason }, { onSuccess: () => setReasonKind(null) })}
          onClose={() => setReasonKind(null)}
        />
      )}
      {reasonKind === 'rejectClerk' && (
        <SealReasonDialog
          title="Từ chối yêu cầu đóng dấu"
          subject={subject}
          code={request.code}
          description="Phiếu bị khóa, không đi tiếp luồng."
          label="Lý do từ chối"
          placeholder="Nhập lý do từ chối (bắt buộc, tối thiểu 10 ký tự)"
          confirmLabel="Xác nhận"
          minLength={DECISION_REASON_MIN_LENGTH}
          destructive
          pending={rejectClerk.isPending}
          onConfirm={(reason) => rejectClerk.mutate({ id, reason }, { onSuccess: () => setReasonKind(null) })}
          onClose={() => setReasonKind(null)}
        />
      )}

      {reasonKind === 'cancel' && (
        <SealReasonDialog
          title="Hủy yêu cầu đóng dấu"
          subject={subject}
          code={request.code}
          description="Phiếu chuyển sang Đã hủy, rút khỏi luồng duyệt và không mở lại được."
          label="Lý do hủy"
          placeholder="Không cần đóng dấu nữa, lập nhầm phiếu…"
          confirmLabel="Xác nhận"
          destructive
          pending={cancel.isPending}
          onConfirm={(reason) => cancel.mutate({ id, reason }, { onSuccess: () => setReasonKind(null) })}
          onClose={() => setReasonKind(null)}
        />
      )}

      {approveOpen && (
        <SealApproveDialog
          subject={subject}
          pending={approve.isPending || engineAction.isPending}
          onConfirm={() => decide('approve', '', () => setApproveOpen(false))}
          onClose={() => setApproveOpen(false)}
        />
      )}
    </>
  )
}
