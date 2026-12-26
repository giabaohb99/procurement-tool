import { INSTANCE_STATUS, TASK_STATUS } from '@/modules/approval/types/approval'
import type { ApprovalTrail } from '@/modules/approval/types/approval'

/** Phiên kẹt vì máy không tìm được người duyệt (ví dụ phòng chưa có trưởng phòng), plan điều 54. */
export function isApprovalBlocked(trail: ApprovalTrail | null | undefined): boolean {
  return trail?.instance?.status === INSTANCE_STATUS.blocked
}

/**
 * Người xem được bày nút *Rút lại* trên Yêu cầu / Đơn hàng sản xuất không (plan điều 54). Cùng ba điều kiện máy chủ kiểm ở
 * `approval.action_service.withdraw`:
 * - phiên còn chạy hoặc đang kẹt vì không tìm được người duyệt;
 * - người xem chính là người gửi duyệt (so mã nhân sự; 0 hay trống là chưa gắn hồ sơ nên không ai khớp);
 * - chưa ai duyệt chặng nào (đơn: chưa bộ phận nào duyệt).
 * Máy chủ vẫn là chốt thật; hàm này chỉ để khỏi bày nút cho người bấm vào sẽ lỗi.
 */
export function canWithdrawApproval(trail: ApprovalTrail | null | undefined, employeeId: number | null | undefined): boolean {
  const instance = trail?.instance
  if (!instance) return false
  if (instance.status !== INSTANCE_STATUS.running && instance.status !== INSTANCE_STATUS.blocked) return false
  if (!employeeId || instance.started_by_employee_id !== employeeId) return false
  return !(trail.tasks ?? []).some((task) => task.status === TASK_STATUS.approved)
}
