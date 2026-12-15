import { INSTANCE_STATUS, TASK_STATUS } from '@/modules/approval/types/approval'
import type { ApprovalTrail } from '@/modules/approval/types/approval'

/**
 * Người xem được bày nút *Rút phiên duyệt* trên phiếu kho không (phase-02 mục 12.4, G13): cùng ba điều kiện máy chủ kiểm ở
 * `approval.action_service.withdraw`:
 * - phiên còn chạy hoặc đang kẹt vì không tìm được người duyệt;
 * - người xem chính là người trình (so mã nhân sự; 0 là chưa gắn hồ sơ nên không ai khớp);
 * - chưa ai duyệt chặng nào (đã có chữ ký thì phải nhờ người duyệt từ chối).
 * Máy chủ vẫn là chốt thật; hàm này chỉ để khỏi bày nút cho người bấm vào sẽ lỗi.
 */
export function canWithdrawStockReview(trail: ApprovalTrail | null | undefined, employeeId: number | null | undefined): boolean {
  const instance = trail?.instance
  if (!instance) return false
  if (instance.status !== INSTANCE_STATUS.running && instance.status !== INSTANCE_STATUS.blocked) return false
  if (!employeeId || instance.started_by_employee_id !== employeeId) return false
  return !(trail.tasks ?? []).some((task) => task.status === TASK_STATUS.approved)
}
