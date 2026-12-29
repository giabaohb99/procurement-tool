import type { ApprovalDecision } from '../hooks/use-leave'

const DECIDED_VERB: Record<ApprovalDecision, string> = {
  approve: 'duyệt',
  return: 'trả về',
  reject: 'từ chối',
}

/** Đơn / phiếu đi đâu sau quyết định. Màn không biết còn chặng duyệt sau hay không nên không nói chuyển bước. */
function decidedDetail(decided: ApprovalDecision, noun: 'đơn' | 'phiếu'): string {
  const subject = noun === 'đơn' ? 'Đơn' : 'Phiếu'
  if (decided === 'return') return `${subject} đã quay về người lập để chỉnh sửa`
  if (decided === 'reject') return `${subject} đã kết thúc`
  return 'Hệ thống đã ghi nhận, bạn không cần làm gì thêm'
}

export interface LeaveDecidedOutcome {
  /** Câu chính, ví dụ "Bạn đã duyệt đơn này". */
  title: string
  /** Dòng phụ theo đúng quyết định vừa bấm. */
  detail: string
}

/**
 * Dùng cho đơn nghỉ phép, phiếu nghỉ bù, phiếu thanh toán nghỉ phép (cùng luật xem CR-260).
 *
 * Câu trạng thái (câu chính + dòng phụ) sau khi người duyệt vừa ra quyết định mà đọc lại đơn bị 404 / 403, hoặc `null` khi không phải ca đó.
 *
 * Người duyệt xem được đơn nhờ đang có việc chờ (CR-260); ký xong là hết việc, đọc lại bị chặn (đúng thiết kế, không nới quyền
 * xem). React Query giữ dữ liệu cũ khi lượt đọc lại lỗi, nên màn vẫn hiện "Chờ duyệt" cùng các nút duyệt (Agent 4 soát dev
 * 28/12). Có câu này thì màn thay bằng trạng thái đã xử lý theo đúng quyết định vừa bấm.
 */
export function leaveDecidedOutcome(
  decided: ApprovalDecision | null,
  error: unknown,
  noun: 'đơn' | 'phiếu' = 'đơn',
): LeaveDecidedOutcome | null {
  if (!decided) return null
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  if (status !== 404 && status !== 403) return null
  return { title: `Bạn đã ${DECIDED_VERB[decided]} ${noun} này`, detail: decidedDetail(decided, noun) }
}
