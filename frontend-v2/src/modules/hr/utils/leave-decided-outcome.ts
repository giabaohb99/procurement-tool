import type { ApprovalDecision } from '../hooks/use-leave'

const DECIDED_VERB: Record<ApprovalDecision, string> = {
  approve: 'duyệt',
  return: 'trả về',
  reject: 'từ chối',
}

/**
 * Dùng cho đơn nghỉ phép, phiếu nghỉ bù, phiếu thanh toán nghỉ phép (cùng luật xem CR-260).
 *
 * Câu trạng thái sau khi người duyệt vừa ra quyết định mà đọc lại đơn bị 404 / 403, hoặc `null` khi không phải ca đó.
 *
 * Người duyệt xem được đơn nhờ đang có việc chờ (CR-260); ký xong là hết việc, đọc lại bị chặn (đúng thiết kế, không nới quyền
 * xem). React Query giữ dữ liệu cũ khi lượt đọc lại lỗi, nên màn vẫn hiện "Chờ duyệt" cùng các nút duyệt (Agent 4 soát dev
 * 28/12). Có câu này thì màn thay bằng trạng thái đã xử lý theo đúng quyết định vừa bấm.
 */
export function leaveDecidedOutcome(
  decided: ApprovalDecision | null,
  error: unknown,
  noun: 'đơn' | 'phiếu' = 'đơn',
): string | null {
  if (!decided) return null
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  return status === 404 || status === 403 ? `Bạn đã ${DECIDED_VERB[decided]} ${noun} này` : null
}
