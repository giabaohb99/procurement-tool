import type { StatusTone } from '@/shared/ui/status-tone'

/**
 * 18 trạng thái của Đơn hàng sản xuất, mã cách nhau 10 (thiết kế dữ liệu mục 4.3).
 * Nhãn chính thức do máy chủ trả (`status_label`); bảng này giữ màu, nhóm và nhãn dự phòng cho dữ
 * liệu mẫu. `auto` = máy tự đặt (sáu trạng thái đã chắc luật, plan mục 5.1).
 */
export interface OrderStatusDef {
  code: number
  label: string
  tone: StatusTone
  auto: boolean
  managerOnly?: boolean
}

export const ORDER_STATUS = {
  NOT_SENT: 10,
  LEGAL_PENDING: 20,
  NO_SCHEDULE: 30,
  SCHEDULED: 40,
  WAIT_MATERIAL: 50,
  IN_PROGRESS: 60,
  READY_AT_PROCESSOR: 70,
  RECEIVING: 80,
  WAIT_LAB: 90,
  WAIT_PLAN: 100,
  WAIT_INVOICE: 110,
  READY_TO_DELIVER: 120,
  LABEL_CHECK: 130,
  WAIT_LABEL_SIGN: 140,
  LOOSE_AT_PROCESSOR: 150,
  ON_HOLD: 160,
  COMPLETED: 170,
  CANCELLED: 180,
} as const

export const ORDER_STATUS_DEFS: OrderStatusDef[] = [
  { code: 10, label: 'Chưa gửi đơn', tone: 'neutral', auto: true },
  { code: 20, label: 'Bổ sung Pháp lý', tone: 'pending', auto: true },
  { code: 30, label: 'Chưa có lịch SX', tone: 'progress', auto: true },
  { code: 40, label: 'Đã có lịch SX', tone: 'progress', auto: true },
  { code: 50, label: 'Chờ nhập kho NL/BTP', tone: 'pending', auto: false },
  { code: 60, label: 'Thành phẩm dở dang', tone: 'progress', auto: false },
  { code: 70, label: 'Hàng sẵn kho', tone: 'progress', auto: false },
  { code: 80, label: 'Đang nhận hàng', tone: 'progress', auto: true },
  { code: 90, label: 'Đã lấy hàng, chờ kq test ngoại dạng', tone: 'progress', auto: false },
  { code: 100, label: 'Chờ phương án', tone: 'pending', auto: false },
  { code: 110, label: 'Chờ lấy hoá đơn', tone: 'pending', auto: false },
  { code: 120, label: 'Đủ điều kiện giao hàng', tone: 'done', auto: false },
  { code: 130, label: 'Kiểm tra nhãn', tone: 'pending', auto: false },
  { code: 140, label: 'Chờ Ký BB nhãn', tone: 'pending', auto: false },
  { code: 150, label: 'TP lẻ tồn kho NCC', tone: 'handoff', auto: false },
  { code: 160, label: 'Tạm ngưng', tone: 'pending', auto: false },
  { code: 170, label: 'Hoàn thành', tone: 'done', auto: true },
  { code: 180, label: 'Hủy đơn', tone: 'danger', auto: false, managerOnly: true },
]

/**
 * Thứ tự hiện trong ô chọn trạng thái (bộ lọc danh sách, hộp Đổi trạng thái), theo bản mẫu 1.1: nhóm đổi tay trước
 * (Hủy đơn, Tạm ngưng, nhãn, kho, hóa đơn...), nhóm máy tự đặt sau, đi ngược tiến trình từ Hoàn thành về Chưa gửi đơn.
 */
export const ORDER_STATUS_MENU_ORDER: readonly number[] = [180, 160, 130, 140, 150, 50, 60, 70, 90, 100, 110, 120, 170, 80, 40, 30, 20, 10]

/** Sắp một danh sách có `code` theo thứ tự ô chọn của bản mẫu; mã lạ đứng cuối. */
export function byMenuOrder<T extends { code: number }>(rows: readonly T[]): T[] {
  const rank = (code: number) => {
    const index = ORDER_STATUS_MENU_ORDER.indexOf(code)
    return index < 0 ? ORDER_STATUS_MENU_ORDER.length : index
  }
  return [...rows].sort((a, b) => rank(a.code) - rank(b.code))
}

const BY_CODE = new Map(ORDER_STATUS_DEFS.map((def) => [def.code, def]))

export function orderStatusDef(code: number): OrderStatusDef {
  return BY_CODE.get(code) ?? { code, label: `Trạng thái ${code}`, tone: 'neutral', auto: false }
}

/** Ba trạng thái làm yêu cầu hiện nhãn *Đang vướng* (plan mục 5.2). */
export const BLOCKING_ORDER_STATUSES: readonly number[] = [
  ORDER_STATUS.ON_HOLD,
  ORDER_STATUS.LEGAL_PENDING,
  ORDER_STATUS.WAIT_PLAN,
]

/** Tình trạng duyệt cả đơn (thiết kế dữ liệu `approval_state`). */
export const APPROVAL_STATE = {
  NOT_SUBMITTED: 1,
  IN_REVIEW: 2,
  APPROVED: 3,
  RETURNED: 4,
  REJECTED: 5,
} as const

/** Chữ phụ cạnh trạng thái *Chưa gửi đơn* (plan mục 5.1 dòng 6). Đã có ngày gửi hoặc đơn hủy thì không có. */
export function approvalSubLabel(input: {
  approval_state: number
  approval_done: number
  approval_total: number
  sent_date: string | null
  status: number
}): string {
  if (input.sent_date || input.status === ORDER_STATUS.CANCELLED) return ''
  switch (input.approval_state) {
    case APPROVAL_STATE.NOT_SUBMITTED:
      return 'nháp'
    case APPROVAL_STATE.APPROVED:
      return 'đủ duyệt'
    case APPROVAL_STATE.RETURNED:
      return 'bị trả lại'
    case APPROVAL_STATE.REJECTED:
      return 'bị từ chối'
    default:
      return `đang duyệt ${input.approval_done}/${input.approval_total}`
  }
}

/**
 * Nhãn DUY NHẤT của đơn ở đầu trang chi tiết (plan điều 63), gộp trạng thái với tình trạng duyệt: đơn nháp là *Nháp*,
 * không kèm *Chưa gửi đơn*. Đặt tay hay đã đóng, đã hủy thì theo trạng thái.
 */
export function orderHeadStatus(order: {
  status: number
  status_label: string
  status_mode: number
  closed: boolean
  approval_state: number
  approval_done: number
  approval_total: number
}): { label: string; tone: StatusTone } {
  const own = { label: order.status_label || orderStatusDef(order.status).label, tone: orderStatusDef(order.status).tone }
  if (order.status_mode === 2 || order.closed || order.status === ORDER_STATUS.CANCELLED) return own
  switch (order.approval_state) {
    case APPROVAL_STATE.NOT_SUBMITTED:
      return { label: 'Nháp', tone: 'neutral' }
    case APPROVAL_STATE.RETURNED:
      return { label: 'Bị trả lại', tone: 'pending' }
    case APPROVAL_STATE.REJECTED:
      return { label: 'Bị từ chối', tone: 'danger' }
  }
  if (order.status !== ORDER_STATUS.NOT_SENT) return own
  return order.approval_state === APPROVAL_STATE.APPROVED
    ? { label: 'Đủ duyệt, chưa gửi đơn', tone: 'progress' }
    : { label: `Đang duyệt ${order.approval_done}/${order.approval_total}`, tone: 'pending' }
}
