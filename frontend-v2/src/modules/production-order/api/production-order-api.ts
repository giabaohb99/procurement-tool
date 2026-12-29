import { apiGet, apiPatch, apiPost, apiPut, downloadFile } from '@/core/api'

import { orderStatusDef } from '../config/order-status'
import { REQUEST_STATUS } from '../config/request-status'
import { MOCK_ME, MOCK_TODAY, mockName, mockProduct } from '../mock/mock-catalog'
import { effectiveOrderStatus, lineQuantities, orderWarning, requestLineProgress } from '../mock/mock-calc'
import { getMockDb } from '../mock/mock-db'
import { MockApiError, matchesQuery, mockDelay, mockNotFound, paginate, qty, sortRows } from '../mock/mock-util'
import type { MockOrder, MockRequest, MockRequestLine } from '../mock/mock-types'
import type { CopyResult, IdCode, PageResult } from '../types/common'
import type {
  DeptActionResult,
  DeptInfo,
  DeptRowInput,
  OrderApprovalBranch,
  OrderDatesPatch,
  OrderLineChecks,
  OrderHeaderPatch,
  OrderLinePackage,
  OrderPrintPreview,
  ReceivingList,
  OrderMutationResult,
  OrderPrefill,
  OrderSaveInput,
  OrderStatusOptions,
  SplitResult,
  SplitTarget,
  OrderSaveResult,
  ProductionOrderDetail,
  ProductionOrderListItem,
  ProductionOrderListParams,
  ProductionOrderListResult,
  WaitingLine,
  WaitingLineParams,
} from '../types/production-order'
import { isMock } from './data-source'
import { listOrderOwners } from './lookup-api'
import { mockApproveDept, mockDecideDept, mockGetDept, mockPatchReadyDates, mockSaveDept } from './production-dept-mock'
import {
  mockGetOrder,
  mockGetOrderLine,
  mockPrintPreview,
  mockReceivingList,
  mockCloseOrder,
  mockCopyOrder,
  mockOrderBranches,
  mockStatusOptions,
  mockReopenOrder,
  mockSetStatus,
  mockSplitOrder,
  mockSplitTargets,
  mockStatusAuto,
  mockOrderLog,
  mockPatchDates,
  mockPatchLineChecks,
  mockPatchOrder,
  mockPrefill,
  mockSaveOrder,
  mockSubmitOrder,
} from './production-order-mock'

const BASE = '/api/production-orders'

/**
 * Danh sách Đơn hàng sản xuất (hop-dong-api.md mục 6.1).
 *
 * Mẫu cho mọi hàm của thư mục: một hàm xuất ra, bên trong hỏi `isMock(khu)`; nhánh mock dựng đúng
 * dạng máy chủ trả từ kho `mock/`, nhánh thật gọi `@/core/api`. Màn và hook không biết nguồn nào.
 */
export async function listProductionOrders(params: ProductionOrderListParams = {}): Promise<ProductionOrderListResult> {
  if (isMock('order')) return mockListOrders(params)
  //  Máy chủ nhận nhiều trạng thái dạng `status=10,20` (parse_int_list), không phải mảng.
  const { status, ...rest } = params
  return apiGet<ProductionOrderListResult>(BASE, { params: { ...rest, status: status?.length ? status.join(',') : undefined } })
}

/** Thẻ Chờ lên đơn (mục 6.2). */
export async function listWaitingLines(params: WaitingLineParams = {}): Promise<PageResult<WaitingLine>> {
  if (isMock('order')) return mockListWaitingLines(params)
  return apiGet<PageResult<WaitingLine>>(`${BASE}/waiting-lines`, { params })
}

/**
 * *Bỏ phần còn lại* của một dòng yêu cầu (plan mục 15 điều 19). Đường máy chủ là ĐỀ XUẤT, chờ Agent 5 ghi
 * vào hợp đồng; đổi ở đây nếu tên khác.
 */
export async function skipRemaining(requestLineId: number, reason: string): Promise<void> {
  if (isMock('order')) return mockSkip(requestLineId, reason)
  await apiPost(`${BASE}/waiting-lines/${requestLineId}/skip`, { reason })
}

/** Quản lý sản xuất *Hoàn lại* phần đã bỏ. */
export async function restoreRemaining(requestLineId: number): Promise<void> {
  if (isMock('order')) return mockRestore(requestLineId)
  await apiPost(`${BASE}/waiting-lines/${requestLineId}/restore`, {})
}

/**
 * Xuất Excel danh sách đơn theo bộ lọc đang xem; có `ids` thì chỉ các đơn đã chọn (A1 chốt câu 3; `ids`
 * là đề xuất thêm cho mục 6.1). Dữ liệu mẫu không có tệp nên báo lỗi rõ.
 */
export async function exportProductionOrders(params: ProductionOrderListParams & { ids?: number[] }): Promise<void> {
  if (isMock('order')) throw new MockApiError('Xuất Excel chạy được khi màn đã nối máy chủ. Đang xem dữ liệu mẫu.')
  const { ids, status, ...rest } = params
  await downloadFile(`${BASE}/export`, 'don-hang-san-xuat.xlsx', {
    ...rest,
    status: status?.join(','),
    ids: ids?.length ? ids.join(',') : undefined,
  })
}

/** Điền sẵn trang tạo đơn theo các dòng yêu cầu đã tick (mục 6.3). Trang sửa cũng gọi để biết số còn chờ. */
export async function getOrderPrefill(requestLineIds: number[]): Promise<OrderPrefill> {
  if (isMock('order')) return mockPrefill(requestLineIds)
  return apiGet<OrderPrefill>(`${BASE}/prefill`, { params: { request_line_ids: requestLineIds.join(',') } })
}

/** Gói chính của trang chi tiết (mục 6.4). */
export async function getProductionOrder(id: number): Promise<ProductionOrderDetail> {
  if (isMock('order')) return mockGetOrder(id)
  return apiGet<ProductionOrderDetail>(`${BASE}/${id}`)
}

/** Tạo (`id` null) hoặc sửa cả đơn (mục 6.3). Cảnh báo không chặn đi kèm kết quả. */
export async function saveProductionOrder(id: number | null, input: OrderSaveInput): Promise<OrderSaveResult> {
  if (isMock('order')) return mockSaveOrder(id, input)
  return id === null ? apiPost<OrderSaveResult>(BASE, input) : apiPut<OrderSaveResult>(`${BASE}/${id}`, input)
}

/** Sửa nhanh ô chữ, người phụ trách, ngày đơn (mục 6.5). */
export async function patchProductionOrder(id: number, patch: OrderHeaderPatch): Promise<OrderMutationResult> {
  if (isMock('order')) return mockPatchOrder(id, patch)
  return apiPatch<OrderMutationResult>(`${BASE}/${id}`, patch)
}

/** Ba ngày mốc; lưu xong máy tính lại trạng thái (mục 6.5). */
export async function patchOrderDates(id: number, patch: OrderDatesPatch): Promise<OrderMutationResult> {
  if (isMock('order')) return mockPatchDates(id, patch)
  return apiPatch<OrderMutationResult>(`${BASE}/${id}/dates`, patch)
}

/** Nhân bản thành đơn nháp mới (plan điều 58, hợp đồng 8.5). */
export async function copyProductionOrder(id: number): Promise<CopyResult> {
  const created = isMock('order') ? await mockCopyOrder(id) : await apiPost<IdCode>(`${BASE}/${id}/copy`, {})
  return { ...created, message: `Đã nhân bản thành đơn nháp ${created.code}` }
}

/** `version`: số phiên bản của bản đơn đang xem, để không gửi duyệt nhầm bản người khác vừa sửa (A1 chốt L25). */
export async function submitProductionOrder(id: number, version?: number): Promise<OrderMutationResult> {
  if (isMock('order')) return mockSubmitOrder(id)
  return apiPost<OrderMutationResult>(`${BASE}/${id}/submit`, version === undefined ? {} : { content_version: version })
}

/**
 * Nhánh duyệt của lưới bảy bộ phận. Máy chủ chưa trả (chờ G1 thêm tên nhánh vào đường duyệt chung):
 * nhánh thật trả `null` để màn chỉ vẽ dòng thời gian duyệt.
 */
export async function listOrderBranches(id: number): Promise<OrderApprovalBranch[] | null> {
  if (isMock('order')) return mockOrderBranches(id)
  return null
}

/** Dòng nhật ký cho thẻ Lịch sử thao tác khi khu đơn còn dữ liệu mẫu; nối máy chủ thì thẻ tự đọc AuditTimeline. */
export function orderMockAuditEntries(id: number): { at: string; by_name: string; text: string }[] {
  return isMock('order') ? mockOrderLog(id) : []
}

/** Đơn đích hợp lệ để tách sang (mục 6.6). */
export async function listSplitTargets(id: number): Promise<SplitTarget[]> {
  if (isMock('order')) return mockSplitTargets(id)
  return apiGet<SplitTarget[]>(`${BASE}/${id}/split-targets`)
}

/** Tách các dòng sang đơn mới (`targetId` null) hoặc đơn nháp cùng nơi gia công. */
export async function splitProductionOrder(id: number, lineIds: number[], targetId: number | null): Promise<SplitResult> {
  if (isMock('order')) return mockSplitOrder(id, lineIds, targetId)
  return apiPost<SplitResult>(`${BASE}/${id}/split`, { line_ids: lineIds, target_order_id: targetId })
}

/** Các lựa chọn của hộp Đổi trạng thái, tính theo đơn lúc này (mục 6.7). */
export async function getOrderStatusOptions(id: number): Promise<OrderStatusOptions> {
  if (isMock('order')) return mockStatusOptions(id)
  return apiGet<OrderStatusOptions>(`${BASE}/${id}/status-options`)
}

/** Người chọn làm phụ trách đơn được: có quyền ghi đơn của công ty đó (mục 6.5, plan điều 70). */
export async function listOwnerOptions(id: number): Promise<{ id: number; name: string }[]> {
  if (isMock('order')) return listOrderOwners()
  return apiGet<{ id: number; name: string }[]>(`${BASE}/${id}/owner-options`)
}

export async function setOrderStatus(id: number, status: number, reason: string): Promise<OrderMutationResult> {
  if (isMock('order')) return mockSetStatus(id, status, reason)
  return apiPost<OrderMutationResult>(`${BASE}/${id}/status`, { status, reason })
}

export async function resetOrderStatusAuto(id: number): Promise<OrderMutationResult> {
  if (isMock('order')) return mockStatusAuto(id)
  return apiPost<OrderMutationResult>(`${BASE}/${id}/status/auto`, {})
}

/** Đóng đơn (mục 6.8); chưa nhận đủ thì lý do bắt buộc. */
export async function closeProductionOrder(id: number, reason: string): Promise<OrderMutationResult> {
  if (isMock('order')) return mockCloseOrder(id, reason)
  return apiPost<OrderMutationResult>(`${BASE}/${id}/close`, { reason })
}

export async function reopenProductionOrder(id: number): Promise<OrderMutationResult> {
  if (isMock('order')) return mockReopenOrder(id)
  return apiPost<OrderMutationResult>(`${BASE}/${id}/reopen`, {})
}

/** Khung ghi của một bộ phận (mục 6.9): ô dựng theo định nghĩa trả về. */
export async function getDeptInfo(id: number, deptCode: string): Promise<DeptInfo> {
  if (isMock('order')) return mockGetDept(id, deptCode)
  return apiGet<DeptInfo>(`${BASE}/${id}/depts/${deptCode}`)
}

export async function saveDeptInfo(id: number, deptCode: string, rows: DeptRowInput[]): Promise<DeptActionResult> {
  if (isMock('order')) return mockSaveDept(id, deptCode, rows)
  return apiPut<DeptActionResult>(`${BASE}/${id}/depts/${deptCode}`, { rows })
}

/** Lưu rồi duyệt nhánh trong cùng giao dịch; dòng chưa đạt thì máy chủ cảnh báo, vẫn duyệt. */
export async function approveDept(
  id: number,
  deptCode: string,
  rows: DeptRowInput[],
  comment: string,
): Promise<DeptActionResult> {
  if (isMock('order')) return mockApproveDept(id, deptCode, rows, comment)
  return apiPost<DeptActionResult>(`${BASE}/${id}/depts/${deptCode}/approve`, { rows, comment })
}

/** Trả lại để sửa, hoặc từ chối cả đơn; lý do bắt buộc. */
export async function decideDept(id: number, deptCode: string, kind: 'return' | 'reject', reason: string): Promise<DeptActionResult> {
  if (isMock('order')) return mockDecideDept(id, deptCode, kind, reason)
  return apiPost<DeptActionResult>(`${BASE}/${id}/depts/${deptCode}/${kind}`, { reason })
}

/** Phần của dòng trong gói popup (mục 7.1): ô khóa, quyền sửa số đặt, số mẫu. */
export async function getOrderLine(id: number, lineId: number): Promise<OrderLinePackage> {
  if (isMock('order')) return mockGetOrderLine(id, lineId)
  return apiGet<OrderLinePackage>(`${BASE}/${id}/lines/${lineId}`)
}

/** Dữ liệu cho hộp xem trước *In* (mẫu mặc định 18 cột, dải BẢN NHÁP khi chưa đủ duyệt). */
export async function getOrderPrintPreview(id: number): Promise<OrderPrintPreview> {
  if (isMock('order')) return mockPrintPreview(id)
  return apiGet<OrderPrintPreview>(`${BASE}/${id}/print-preview`)
}

/** Tải tệp Excel đơn gửi nơi gia công. */
export async function downloadOrderPrint(id: number, code: string): Promise<void> {
  if (isMock('order')) throw new MockApiError('Tải tệp chạy được khi màn đã nối máy chủ. Đang xem dữ liệu mẫu.')
  await downloadFile(`${BASE}/${id}/print`, `${code}-don-gui-ncc.xlsx`, { format: 'xlsx' })
}

/** Danh sách hàng cần nhận dạng JSON cho trang in; máy chủ tính số, màn không cộng lại. */
export async function getReceivingList(id: number): Promise<ReceivingList> {
  if (isMock('order')) return mockReceivingList(id)
  return apiGet<ReceivingList>(`${BASE}/${id}/receiving-list`, { params: { format: 'json' } })
}

export async function downloadReceivingList(id: number, code: string): Promise<void> {
  if (isMock('order')) throw new MockApiError('Tải tệp chạy được khi màn đã nối máy chủ. Đang xem dữ liệu mẫu.')
  await downloadFile(`${BASE}/${id}/receiving-list`, `${code}-danh-sach-nhan-hang.xlsx`)
}

/* ---------- dữ liệu mẫu ---------- */

export function toOrderListItem(order: MockOrder): ProductionOrderListItem {
  const db = getMockDb()
  const status = effectiveOrderStatus(order)
  const sums = order.lines.map((line) => lineQuantities(order, line))
  const total = (key: 'qty_produced' | 'qty_received') => sums.reduce((acc, row) => acc + row[key], 0)
  return {
    id: order.id,
    code: order.code,
    order_date: order.order_date,
    processor_id: order.processor_id,
    processor_name: mockName(db.processors, order.processor_id),
    product_codes: [...new Set(order.lines.map((line) => mockProduct(line.product_id).code))],
    status,
    status_label: orderStatusDef(status).label,
    approval_state: order.approval_state,
    approval_done: order.branches.filter((b) => b.state === 3).length,
    approval_total: order.branches.length,
    is_manual: order.manual != null && !order.closed,
    warning: orderWarning(order, MOCK_TODAY).warning,
    sent_date: order.sent_date,
    expected_date: order.expected_date,
    qty_ordered_total: qty(order.lines.reduce((acc, line) => acc + line.qty_ordered, 0)),
    qty_produced_total: qty(total('qty_produced')),
    qty_received_total: qty(total('qty_received')),
    owner_id: order.owner_id,
    owner_name: mockName(db.users, order.owner_id),
  }
}

/** Đơn có nhánh duyệt đang chờ: dữ liệu mẫu coi người đang xem là người duyệt mọi phòng. */
function waitingForMe(order: MockOrder): boolean {
  return order.approval_state === 2 && order.branches.some((b) => b.state === 2)
}

async function mockListOrders(params: ProductionOrderListParams): Promise<ProductionOrderListResult> {
  await mockDelay()
  const db = getMockDb()
  const all = db.orders.map((order) => ({ order, row: toOrderListItem(order) }))
  //  Số trên thẻ lọc trạng thái đếm theo mọi lọc KHÁC trạng thái, như máy chủ.
  const base = all.filter(
    ({ order, row }) =>
      matchesQuery(params.q, row.code, row.processor_name, ...row.product_codes) &&
      (!params.processor_id || row.processor_id === params.processor_id) &&
      (!params.owner_id || row.owner_id === params.owner_id) &&
      (!params.warning || row.warning === params.warning) &&
      (!params.date_from || row.order_date >= params.date_from) &&
      (!params.date_to || row.order_date <= params.date_to) &&
      (!params.approving || row.approval_state === 2) &&
      (!params.manual || row.is_manual) &&
      (!params.my_approval || waitingForMe(order)),
  )
  const statusCounts: Record<string, number> = {}
  for (const { row } of base) statusCounts[row.status] = (statusCounts[row.status] ?? 0) + 1
  const rows = base.map(({ row }) => row)
  const filtered = params.status?.length ? rows.filter((row) => params.status?.includes(row.status)) : rows
  const sorted = sortRows(sortRows(filtered, 'code', 'desc'), params.sort ?? 'order_date', params.order ?? 'desc')
  return {
    ...paginate(sorted, params.page, params.page_size),
    status_counts: statusCounts,
    waiting_line_count: openWaitingLines().length,
    can_copy: true,
  }
}

function openWaitingLines(): { request: MockRequest; line: MockRequestLine }[] {
  const db = getMockDb()
  return db.requests
    .filter((request) => request.base_status === REQUEST_STATUS.WAITING_ORDER)
    .flatMap((request) => request.lines.map((line) => ({ request, line })))
    .filter(({ line }) => requestLineProgress(db, line).qty_remaining > 0)
}

function toWaitingLine(request: MockRequest, line: MockRequestLine): WaitingLine {
  const db = getMockDb()
  const progress = requestLineProgress(db, line)
  const product = mockProduct(line.product_id)
  return {
    request_line_id: line.id,
    request_id: request.id,
    request_code: request.code,
    product_id: product.id,
    product_code: product.code,
    product_name: product.name,
    qty: qty(progress.qty),
    qty_ordered: qty(progress.qty_ordered),
    qty_remaining: qty(progress.qty_remaining),
    need_date: line.need_date,
    wish_processor_id: line.wish_processor_id,
    wish_processor_name: mockName(db.processors, line.wish_processor_id),
    company_id: request.company_id,
    company_name: mockName(db.companies, request.company_id),
    qty_skipped: qty(progress.qty_skipped),
    skip_reason: line.skip?.reason ?? '',
    skipped_by_name: line.skip?.by_name ?? '',
    skipped_at: line.skip?.at ?? null,
    can_skip: true,
    can_restore: true,
  }
}

async function mockListWaitingLines(params: WaitingLineParams): Promise<PageResult<WaitingLine>> {
  await mockDelay()
  const db = getMockDb()
  const source = params.skipped
    ? db.requests
        .filter((request) => request.base_status === REQUEST_STATUS.WAITING_ORDER)
        .flatMap((request) => request.lines.filter((line) => line.skip).map((line) => ({ request, line })))
    : openWaitingLines()
  const rows = source
    .map(({ request, line }) => toWaitingLine(request, line))
    .filter(
      (row) =>
        matchesQuery(params.q, row.product_code, row.product_name, row.request_code) &&
        (!params.company_id || row.company_id === params.company_id) &&
        (!params.wish_processor_id || row.wish_processor_id === params.wish_processor_id),
    )
    .sort((a, b) => a.need_date.localeCompare(b.need_date) || a.request_line_id - b.request_line_id)
  return paginate(rows, params.page, params.page_size)
}

function findRequestLine(requestLineId: number): MockRequestLine {
  const line = getMockDb().requests.flatMap((r) => r.lines).find((l) => l.id === requestLineId)
  if (!line) throw mockNotFound('dòng yêu cầu')
  return line
}

async function mockSkip(requestLineId: number, reason: string): Promise<void> {
  await mockDelay()
  if (!reason.trim()) throw new MockApiError('Cần ghi lý do bỏ phần còn lại', 400, [{ field: 'reason', message: 'Cần ghi lý do' }])
  const line = findRequestLine(requestLineId)
  const remaining = requestLineProgress(getMockDb(), line).qty_remaining
  if (remaining <= 0) throw new MockApiError('Dòng này không còn số chờ lên đơn')
  line.skip = { qty: remaining, reason: reason.trim(), by_name: MOCK_ME, at: MOCK_TODAY }
}

async function mockRestore(requestLineId: number): Promise<void> {
  await mockDelay()
  const line = findRequestLine(requestLineId)
  if (!line.skip) throw new MockApiError('Dòng này chưa bỏ phần còn lại')
  line.skip = null
}

/** Bốn ô nhãn và vật tư bao bì của dòng (plan điều 59, 61): gửi ô nào đổi ô đó. */
export async function patchLineChecks(
  orderId: number,
  lineId: number,
  patch: Partial<OrderLineChecks>,
): Promise<{ warnings?: { code: string; message: string }[] }> {
  if (isMock('order')) return mockPatchLineChecks(orderId, lineId, patch)
  return apiPatch(`${BASE}/${orderId}/lines/${lineId}/checks`, patch)
}

export interface DeptReadyDates {
  order_line_id: number
  ready_date_internal?: string | null
  ready_date_tax?: string | null
}

/** Sửa hai ngày đủ sau khi khối đã duyệt (điều 61, L16). Ô không gửi thì giữ nguyên. */
export async function patchReadyDates(id: number, deptCode: string, rows: DeptReadyDates[]): Promise<void> {
  if (isMock('order')) return mockPatchReadyDates(id, deptCode, rows)
  await apiPatch(`${BASE}/${id}/depts/${deptCode}/ready-dates`, { rows })
}

/** Gợi ý cho ô có danh mục của khung bộ phận (điều 61, L15); người dùng vẫn gõ được chữ ngoài danh mục. */
export async function searchDeptLookup(source: string, q: string, productId?: number): Promise<{ value: string; label: string }[]> {
  if (isMock('order')) return []
  return apiGet(`${BASE}/meta/dept-lookup`, { params: { source, q: q || undefined, product_id: productId } })
}
