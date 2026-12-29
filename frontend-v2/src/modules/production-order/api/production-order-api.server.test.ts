import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const api = vi.hoisted(() => ({
  apiGet: vi.fn(async () => ({})),
  apiPost: vi.fn(async () => ({})),
  apiPut: vi.fn(async () => ({})),
  apiPatch: vi.fn(async () => ({})),
  downloadFile: vi.fn(async () => undefined),
}))
vi.mock('@/core/api', () => api)

import { DATA_SOURCE } from './data-source'
import { listCompanies } from './lookup-api'
import { getOrderPayables, patchLinePrice } from './production-payable-api'
import {
  approveDept,
  closeProductionOrder,
  decideDept,
  getDeptInfo,
  saveDeptInfo,
  exportProductionOrders,
  getOrderStatusOptions,
  listOwnerOptions,
  listSplitTargets,
  reopenProductionOrder,
  resetOrderStatusAuto,
  setOrderStatus,
  splitProductionOrder,
  getOrderPrefill,
  getProductionOrder,
  listOrderBranches,
  listProductionOrders,
  listWaitingLines,
  patchOrderDates,
  patchProductionOrder,
  restoreRemaining,
  saveProductionOrder,
  skipRemaining,
  submitProductionOrder,
} from './production-order-api'

const saved = { ...DATA_SOURCE }
beforeEach(() => {
  DATA_SOURCE.order = 'api'
  DATA_SOURCE.payable = 'api'
  Object.values(api).forEach((fn) => fn.mockClear())
})
afterEach(() => Object.assign(DATA_SOURCE, saved))

/** Nhánh máy chủ của M5, M6, M7: đúng đường và tham số của order_controller.py (hợp đồng mục 6.1 tới 6.5). */
describe('production-order-api gọi máy chủ', () => {
  it('danh sách: nhiều trạng thái gửi dạng chuỗi phẩy; Chờ lên đơn, bỏ, hoàn lại', async () => {
    await listProductionOrders({ status: [10, 20], my_approval: 1, page: 2 })
    expect(api.apiGet).toHaveBeenCalledWith('/api/production-orders', { params: { my_approval: 1, page: 2, status: '10,20' } })
    await listProductionOrders({})
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders', { params: { status: undefined } })
    await listWaitingLines({ skipped: 1, q: 'HH' })
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/waiting-lines', { params: { skipped: 1, q: 'HH' } })
    await skipRemaining(1201, 'Khách đổi ý')
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/waiting-lines/1201/skip', { reason: 'Khách đổi ý' })
    await restoreRemaining(1201)
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/waiting-lines/1201/restore', {})
  })

  it('xuất Excel theo bộ lọc hoặc các dòng đã chọn', async () => {
    await exportProductionOrders({ status: [30], ids: [31, 32] })
    expect(api.downloadFile).toHaveBeenCalledWith('/api/production-orders/export', 'don-hang-san-xuat.xlsx', {
      status: '30',
      ids: '31,32',
    })
  })

  it('trang tạo, sửa: điền sẵn, tạo, sửa cả đơn', async () => {
    await getOrderPrefill([11, 12])
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/prefill', { params: { request_line_ids: '11,12' } })
    const input = { company_id: 1, processor_id: 2, order_date: '2026-12-26', note: '', lines: [] }
    await saveProductionOrder(null, input)
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders', input)
    await saveProductionOrder(31, input)
    expect(api.apiPut).toHaveBeenLastCalledWith('/api/production-orders/31', input)
  })

  it('chi tiết: gói chính, sửa nhanh, ngày mốc, gửi duyệt; lưới bộ phận chờ G1 nên trả null', async () => {
    await getProductionOrder(31)
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/31')
    await patchProductionOrder(31, { note: 'x' })
    expect(api.apiPatch).toHaveBeenLastCalledWith('/api/production-orders/31', { note: 'x' })
    await patchOrderDates(31, { sent_date: null })
    expect(api.apiPatch).toHaveBeenLastCalledWith('/api/production-orders/31/dates', { sent_date: null })
    await submitProductionOrder(31)
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/submit', {})
    expect(await listOrderBranches(31)).toBeNull()
  })

  it('hộp thoại M12: tách, trạng thái, đóng, mở lại (mục 6.6 tới 6.8)', async () => {
    await listSplitTargets(31)
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/31/split-targets')
    await splitProductionOrder(31, [3101], null)
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/split', { line_ids: [3101], target_order_id: null })
    await getOrderStatusOptions(31)
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/31/status-options')
    await listOwnerOptions(31)
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/31/owner-options')
    await setOrderStatus(31, 130, 'Chờ kiểm nhãn')
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/status', { status: 130, reason: 'Chờ kiểm nhãn' })
    await resetOrderStatusAuto(31)
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/status/auto', {})
    await closeProductionOrder(31, '')
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/close', { reason: '' })
    await reopenProductionOrder(31)
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/reopen', {})
  })

  it('khung ghi bộ phận M9 (mục 6.9)', async () => {
    await getDeptInfo(31, 'NVL')
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/31/depts/NVL')
    const rows = [{ order_line_id: 52, state: 1, ready_date_internal: '2027-01-05', ready_date_tax: null, values: { formula: 'CT-01' } }]
    await saveDeptInfo(31, 'NVL', rows)
    expect(api.apiPut).toHaveBeenLastCalledWith('/api/production-orders/31/depts/NVL', { rows })
    await approveDept(31, 'NVL', rows, 'Đủ')
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/depts/NVL/approve', { rows, comment: 'Đủ' })
    await decideDept(31, 'NVL', 'return', 'Thiếu')
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/depts/NVL/return', { reason: 'Thiếu' })
    await decideDept(31, 'NVL', 'reject', 'Sai')
    expect(api.apiPost).toHaveBeenLastCalledWith('/api/production-orders/31/depts/NVL/reject', { reason: 'Sai' })
  })

  it('thẻ Công nợ (mục 8.1): gói công nợ, sửa đơn giá chỉ gửi unit_price', async () => {
    await getOrderPayables(31)
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/31/payables')
    await patchLinePrice(31, 3101, { unit_price: '1250' })
    expect(api.apiPatch).toHaveBeenLastCalledWith('/api/production-orders/31/lines/3101/price', { unit_price: '1250' })
  })

  it('ô công ty đọc danh sách công ty theo phạm vi lập đơn (điều 34)', async () => {
    await listCompanies()
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/production-orders/meta/companies')
  })
})
