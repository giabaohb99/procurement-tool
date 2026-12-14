import type { SalesOrderLineBatch } from '@/modules/customer/types/sales-order'
import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCTION_LINE_STAGE } from '@/shared/constants/statuses'
import type { ListParams } from '@/shared/types/api'
import { stripDiacritics } from '@/shared/utils/vn-text'
import type { CoordinatorAssignment, CoordinatorAssignmentInput } from '../types/production-board'

/** Giá trị "tất cả" của ô chọn trạng thái. KHÔNG dùng `0` — mã 0 có thể là giá trị thật (luật ba bẫy bảng có bộ lọc). */
export const ALL = 'all'

/** Bộ lọc chung của ba bảng theo dõi, đọc thẳng từ URL (chuỗi thô, chưa kiểm). */
export type BoardFilterValues = {
  search: string
  /** id NCC thực tế; rỗng = mọi NCC. */
  supplier: string
  /** id chuyên viên điều phối; rỗng = mọi người. */
  coordinator: string
  /** Mã trạng thái dòng; `ALL` = mọi trạng thái. */
  stage: string
  mine: boolean
  /** Bộ lọc riêng của bảng (Tiến độ gia công: pending | received; Quản lý nhập kho: open | done); `ALL` = không lọc. */
  state?: string
  /** Khoảng ngày sẵn kho NCC (chỉ Tiến độ gia công), dạng YYYY-MM-DD. */
  from?: string
  to?: string
}

/** Khóa xếp máy chủ nhận ở Tiến độ sản xuất và Quản lý nhập kho (`PROGRESS_SORT`). */
export const PROGRESS_SORT_KEYS = ['order_code', 'product_code', 'production_due', 'supplier_ready_date', 'customer_name'] as const
/** Khóa xếp máy chủ nhận ở Tiến độ gia công (`batch_sort`). */
export const BATCH_SORT_KEYS = ['ready_date', 'received_date', 'order_code', 'product_code', 'committed_date'] as const

const STAGE_CODES = new Set(PRODUCTION_LINE_STAGE.map((o) => o.value))
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/

function positiveId(raw: string): number {
  return /^\d+$/.test(raw.trim()) && Number(raw) > 0 ? Number(raw) : 0
}

/** Ngày YYYY-MM-DD có thật (31/02 bị loại); sai thì chuỗi rỗng. */
function validIsoDate(raw: string | undefined): string {
  if (!raw || !ISO_DATE.test(raw)) return ''
  const [y, m, d] = raw.split('-').map(Number)
  const date = new Date(Date.UTC(y, m - 1, d))
  return date.getUTCFullYear() === y && date.getUTCMonth() === m - 1 && date.getUTCDate() === d ? raw : ''
}

/**
 * Dịch bộ lọc + trang + thứ tự thành tham số API. Giá trị lạ trên URL (id không phải số dương, mã trạng thái không có trong bộ
 * mã, ngày sai) bị BỎ chứ không gửi — máy chủ trả 422 cho giá trị sai, và cả bảng thành lỗi chỉ vì một đường dẫn cũ. Khóa xếp
 * ngoài danh sách máy chủ nhận cũng bỏ (luật xếp cột §8: cột bấm mà máy chủ không nhận là lỗi "bấm không ăn").
 */
export function buildBoardParams(
  filters: BoardFilterValues,
  paging: { page: number; pageSize: number; sortBy: string; sortDir: 'asc' | 'desc' },
  options: { sortKeys: readonly string[]; states?: readonly string[] },
): ListParams {
  const params: ListParams = { page: paging.page, page_size: paging.pageSize }
  const search = filters.search.trim()
  if (search) params.search = search
  const supplier = positiveId(filters.supplier)
  if (supplier) params.supplier_id = supplier
  const coordinator = positiveId(filters.coordinator)
  if (coordinator) params.coordinator_employee_id = coordinator
  if (filters.stage !== ALL && STAGE_CODES.has(filters.stage)) params.stage = filters.stage
  if (filters.mine) params.mine = 1
  if (filters.state && filters.state !== ALL && options.states?.includes(filters.state)) params.state = filters.state
  const from = validIsoDate(filters.from)
  const to = validIsoDate(filters.to)
  if (from) params.from = from
  if (to) params.to = to
  if (paging.sortBy && options.sortKeys.includes(paging.sortBy)) {
    params.sort_by = paging.sortBy
    params.sort_dir = paging.sortDir
  }
  return params
}

/** Bảng đang bị thu hẹp bởi bộ lọc nào đó — để câu "bảng rỗng" nói đúng lý do. */
export function isBoardFiltering(filters: BoardFilterValues): boolean {
  return (
    Boolean(filters.search.trim()) ||
    positiveId(filters.supplier) > 0 ||
    positiveId(filters.coordinator) > 0 ||
    (filters.stage !== ALL && STAGE_CODES.has(filters.stage)) ||
    filters.mine ||
    Boolean(filters.state && filters.state !== ALL) ||
    Boolean(validIsoDate(filters.from)) ||
    Boolean(validIsoDate(filters.to))
  )
}

/** "Trễ 3 ngày"; trong hạn, số lạ hay âm thì chuỗi rỗng. */
export function formatLateDays(days: number | null | undefined): string {
  const n = Math.floor(Number(days) || 0)
  return n > 0 ? `Trễ ${n} ngày` : ''
}

/** Đường mở trang đơn sản xuất ở tab Sổ điều phối — mã đơn trên ba bảng theo dõi bấm vào đây. */
export function getOrderDispatchHref(orderId: number): string {
  return `${appRoutes.production.productionOrderDetail(orderId)}?tab=dispatch`
}

/** Tổng của bảng các lần trong popup Ghi nhận hàng: SL sẵn kho, SL nhận, chi phí vận chuyển + chi phí khác. Số lạ tính 0. */
export function summarizeStockInBatches(batches: readonly SalesOrderLineBatch[]): {
  ready: number
  received: number
  shipping: number
} {
  let ready = 0
  let received = 0
  let shipping = 0
  for (const b of batches) {
    ready += Number(b.ready_qty) || 0
    received += Number(b.received_qty) || 0
    shipping += (Number(b.shipping_amount) || 0) + (Number(b.other_cost) || 0)
  }
  return { ready, received, shipping }
}

// ── Phân công chuyên viên điều phối ─────────────────────────────────────────────

/** Biểu mẫu popup Thêm / Sửa phân công. Id 0 = chưa chọn. */
export type AssignmentForm = {
  supplierId: number
  employeeId: number
  backupId: number
  /** 0 = bỏ trống, máy chủ lấy phòng của người chính. */
  departmentId: number
  note: string
  isActive: boolean
}

export const ASSIGNMENT_NOTE_MAX = 500

export function toAssignmentForm(row?: CoordinatorAssignment | null): AssignmentForm {
  return {
    supplierId: row?.supplier_id ?? 0,
    employeeId: row?.employee_id ?? 0,
    backupId: row?.backup_employee_id ?? 0,
    departmentId: row?.department_id ?? 0,
    note: row?.note ?? '',
    isActive: row?.is_active ?? true,
  }
}

/** Lỗi đầu tiên của biểu mẫu phân công — chuỗi rỗng là hợp lệ. Khớp 422 của máy chủ để người dùng biết sớm. */
export function validateAssignmentForm(form: AssignmentForm): string {
  if (!(form.supplierId > 0)) return 'Chọn NCC gia công'
  if (!(form.employeeId > 0)) return 'Chọn chuyên viên điều phối chính'
  if (form.backupId > 0 && form.backupId === form.employeeId) return 'Người dự phòng phải khác người chính'
  if (form.note.trim().length > ASSIGNMENT_NOTE_MAX) return `Ghi chú tối đa ${ASSIGNMENT_NOTE_MAX} ký tự`
  return ''
}

export function toAssignmentInput(form: AssignmentForm): CoordinatorAssignmentInput {
  return {
    employee_id: form.employeeId,
    backup_employee_id: form.backupId > 0 ? form.backupId : 0,
    department_id: form.departmentId > 0 ? form.departmentId : 0,
    note: form.note.trim(),
    is_active: form.isActive,
  }
}

export function isAssignmentFormDirty(initial: AssignmentForm, form: AssignmentForm): boolean {
  return (
    initial.supplierId !== form.supplierId ||
    initial.employeeId !== form.employeeId ||
    initial.backupId !== form.backupId ||
    initial.departmentId !== form.departmentId ||
    initial.note.trim() !== form.note.trim() ||
    initial.isActive !== form.isActive
  )
}

/** Lọc tại chỗ bảng phân công theo từ khóa — khớp mã / tên NCC, người chính, người dự phòng, phòng; bỏ dấu, không phân biệt hoa. */
export function filterAssignments(rows: readonly CoordinatorAssignment[], keyword: string): CoordinatorAssignment[] {
  const needle = stripDiacritics(keyword.trim()).toLowerCase()
  if (!needle) return [...rows]
  return rows.filter((r) =>
    stripDiacritics(
      [r.supplier_code, r.supplier_name, r.employee_name, r.backup_employee_name, r.department_name, r.note].join(' '),
    )
      .toLowerCase()
      .includes(needle),
  )
}
