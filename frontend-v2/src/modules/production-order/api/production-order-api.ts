import { apiGet } from '@/core/api'

import { orderStatusDef } from '../config/order-status'
import { MOCK_TODAY, mockName, mockProduct } from '../mock/mock-catalog'
import { effectiveOrderStatus, lineQuantities, orderWarning, requestLineProgress } from '../mock/mock-calc'
import { getMockDb } from '../mock/mock-db'
import { matchesQuery, mockDelay, paginate, qty, sortRows } from '../mock/mock-util'
import type { MockOrder } from '../mock/mock-types'
import type { ProductionOrderListItem, ProductionOrderListParams, ProductionOrderListResult } from '../types/production-order'
import { isMock } from './data-source'

const BASE = '/production-orders'

/**
 * Danh sách Đơn hàng sản xuất (hop-dong-api.md mục 6.1).
 *
 * Mẫu cho mọi hàm của thư mục: một hàm xuất ra, bên trong hỏi `isMock(khu)`; nhánh mock dựng đúng
 * dạng máy chủ trả từ kho `mock/`, nhánh thật gọi `@/core/api`. Màn và hook không biết nguồn nào.
 */
export async function listProductionOrders(params: ProductionOrderListParams = {}): Promise<ProductionOrderListResult> {
  if (isMock('order')) return mockListOrders(params)
  return apiGet<ProductionOrderListResult>(BASE, { params })
}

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

async function mockListOrders(params: ProductionOrderListParams): Promise<ProductionOrderListResult> {
  await mockDelay()
  const db = getMockDb()
  const all = db.orders.map(toOrderListItem)
  //  Số trên thẻ lọc trạng thái đếm theo mọi lọc KHÁC trạng thái, như máy chủ.
  const base = all.filter(
    (row) =>
      matchesQuery(params.q, row.code, row.processor_name, ...row.product_codes) &&
      (!params.processor_id || row.processor_id === params.processor_id) &&
      (!params.owner_id || row.owner_id === params.owner_id) &&
      (!params.warning || row.warning === params.warning) &&
      (!params.date_from || row.order_date >= params.date_from) &&
      (!params.date_to || row.order_date <= params.date_to) &&
      (!params.approving || row.approval_state === 2) &&
      (!params.manual || row.is_manual),
  )
  const statusCounts: Record<string, number> = {}
  for (const row of base) statusCounts[row.status] = (statusCounts[row.status] ?? 0) + 1
  const filtered = params.status?.length ? base.filter((row) => params.status?.includes(row.status)) : base
  const sorted = sortRows(filtered, params.sort ?? 'order_date', params.order ?? 'desc')
  const waiting = db.requests
    .filter((r) => r.base_status === 30)
    .flatMap((r) => r.lines)
    .filter((line) => requestLineProgress(db, line).qty_remaining > 0).length
  return { ...paginate(sorted, params.page, params.page_size), status_counts: statusCounts, waiting_line_count: waiting }
}
