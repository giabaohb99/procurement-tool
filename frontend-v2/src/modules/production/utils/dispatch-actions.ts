import {
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_DISPATCH_STATUS_CODE as PD,
  PRODUCTION_STATUS_CODE as PS,
} from '@/shared/constants/statuses'
import type { DispatchAssignment, ProductionOrderLine } from '../types/production-order'

/**
 * Nút của thanh duyệt điều phối đơn sản xuất — luồng MỘT vòng (người chủ chốt 11/12/2026, sổ `/ui` C-06):
 * - `approve` — Trưởng bộ phận sản xuất duyệt (Admin sản xuất duyệt thay được), mở popup giao chuyên viên điều phối từng dòng;
 * - `return` — Yêu cầu chỉnh sửa (lý do bắt buộc), trả đơn về Kinh doanh;
 * - `reject` — Hủy bỏ (lý do bắt buộc) = từ chối sản xuất;
 * - `resubmit` — Kinh doanh Gửi lại đơn bị trả về;
 * - `reassign` — đổi chuyên viên điều phối sau khi đã duyệt.
 */
export type DispatchAction = 'approve' | 'return' | 'reject' | 'resubmit' | 'reassign'

export interface DispatchActionContext {
  dispatchStatus: number
  confirmStatus: number
  productionStatus: number
  /** `production_dispatch.write` — Admin sản xuất, duyệt THAY Trưởng bộ phận sản xuất. */
  canDispatchWrite: boolean
  /** `production_dispatch.approve` — Trưởng bộ phận sản xuất, người duyệt chính. */
  canDispatchApprove: boolean
  /** `sales_order.write` — Kinh doanh gửi lại đơn bị trả về. */
  canSalesWrite: boolean
}

/** Đơn đã từ chối / đã hủy / đã sản xuất xong — mọi thao tác điều phối đều khóa (y `_ensure_open` của máy chủ). */
export function isProductionOrderClosed(confirmStatus: number, productionStatus: number): boolean {
  return confirmStatus === PC.REJECTED || confirmStatus === PC.CANCELLED || productionStatus === PS.DONE
}

/** Người xem quyết được bước duyệt: Trưởng bộ phận sản xuất (`approve`) hoặc Admin sản xuất duyệt thay (`write`). */
export function canDecideDispatch(ctx: Pick<DispatchActionContext, 'canDispatchWrite' | 'canDispatchApprove'>): boolean {
  return ctx.canDispatchApprove || ctx.canDispatchWrite
}

/**
 * Người xem chỉ có quyền Admin sản xuất (`write`, không `approve`) — bấm Duyệt là duyệt THAY Trưởng bộ phận sản xuất, nên tiêu đề
 * popup và nút phải ghi rõ. Người có `approve` luôn là duyệt chính, kể cả khi giữ thêm `write`.
 */
export function isApprovingOnBehalf(ctx: Pick<DispatchActionContext, 'canDispatchWrite' | 'canDispatchApprove'>): boolean {
  return ctx.canDispatchWrite && !ctx.canDispatchApprove
}

/**
 * Suy các nút thanh duyệt điều phối người xem được bấm. Bám đúng luật máy chủ: bước chờ duyệt và bước trả Kinh doanh chỉ xử lý
 * khi đơn còn *Chưa xác nhận*; đổi chuyên viên chỉ khi đã duyệt và đơn còn mở. Mã bước lạ (vd mã 2 đã bỏ) không bày nút nào.
 */
export function deriveDispatchActions(ctx: DispatchActionContext): DispatchAction[] {
  if (isProductionOrderClosed(ctx.confirmStatus, ctx.productionStatus)) return []
  const decider = canDecideDispatch(ctx)
  if (ctx.dispatchStatus === PD.ASSIGNED) return decider ? ['reassign'] : []
  if (ctx.confirmStatus !== PC.UNCONFIRMED) return []
  switch (ctx.dispatchStatus) {
    case PD.PENDING_APPROVAL:
      return decider ? ['approve', 'return', 'reject'] : []
    case PD.RETURNED:
      return ctx.canSalesWrite ? ['resubmit'] : []
    default:
      return []
  }
}

/**
 * Vì sao nút *Xác nhận sản xuất* đang khóa — chuỗi rỗng là bấm được. Chưa duyệt và giao điều phối thì chưa ai kiểm 7 nhóm nên lý do
 * đó đứng trước lý do thiếu nhóm Duyệt. Tin cờ `ready` của máy chủ, không tự đếm.
 */
export function getConfirmBlockReason(order: {
  dispatch_status: number
  ready: boolean
  checks_passed: number
  checks_total: number
}): string {
  if (order.dispatch_status !== PD.ASSIGNED) return 'Chưa đủ điều kiện: đơn chưa được TBP sản xuất duyệt và giao điều phối'
  if (!order.ready) return `Chưa đủ điều kiện: ${order.checks_passed}/${order.checks_total || 7} nhóm đã Duyệt`
  return ''
}

/** Người điền sẵn cho một dòng ở popup duyệt: người máy chủ đã tự gán theo bảng phân công, không có thì người gợi ý. 0 = trống. */
export function getInitialCoordinatorId(line: Pick<ProductionOrderLine, 'coordinator_employee_id' | 'suggested_coordinator_id'>): number {
  return line.coordinator_employee_id || line.suggested_coordinator_id || 0
}

/** Bảng phân bổ ban đầu `line_id → employee_id` cho popup. */
export function buildInitialPicks(lines: ProductionOrderLine[]): Record<number, number> {
  const picks: Record<number, number> = {}
  for (const line of lines) picks[line.id] = getInitialCoordinatorId(line)
  return picks
}

/** Các dòng còn chưa có người — popup khóa nút xác nhận khi danh sách này không rỗng (máy chủ cũng trả 422). */
export function findUnassignedLines(lines: ProductionOrderLine[], picks: Record<number, number>): ProductionOrderLine[] {
  return lines.filter((line) => !(picks[line.id] > 0))
}

/** Đổi bảng chọn thành danh sách gửi máy chủ, theo đúng thứ tự dòng; dòng trống bị bỏ (nơi gọi đã chặn trước). */
export function toAssignments(lines: ProductionOrderLine[], picks: Record<number, number>): DispatchAssignment[] {
  return lines
    .filter((line) => picks[line.id] > 0)
    .map((line) => ({ line_id: line.id, coordinator_employee_id: picks[line.id] }))
}
