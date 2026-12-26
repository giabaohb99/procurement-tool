import { beforeEach, describe, expect, it } from 'vitest'

import { resetMockDb } from '../mock/mock-db'
import { listProductionOrders } from './production-order-api'

import { DATA_SOURCE } from './data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


beforeEach(() => resetMockDb())

describe('listProductionOrders (dữ liệu mẫu)', () => {
  it('trả đúng dạng hợp đồng 6.1, mặc định mới nhất trước', async () => {
    const result = await listProductionOrders()
    expect(result.total).toBe(22)
    expect(result.items).toHaveLength(20)
    expect(result.items[0]).toMatchObject({ code: 'DHSX00050', processor_name: 'Nơi gia công 2', status: 10, status_label: 'Chưa gửi đơn' })
    expect(result.items[0].qty_ordered_total).toBe('1220.000')
    expect(result.waiting_line_count).toBeGreaterThan(0)
  })

  it('lọc trạng thái nhưng số trên thẻ vẫn đếm mọi trạng thái', async () => {
    const result = await listProductionOrders({ status: [180] })
    expect(result.items.map((row) => row.code)).toEqual(['DHSX00046'])
    expect(result.status_counts['10']).toBe(5)
  })

  it('tìm không phân biệt dấu, lọc cảnh báo', async () => {
    expect((await listProductionOrders({ q: 'noi gia cong 3' })).items.every((row) => row.processor_id === 3)).toBe(true)
    expect((await listProductionOrders({ q: 'HH-F', warning: 'late' })).items.length).toBeGreaterThan(0)
    expect((await listProductionOrders({ q: 'không có' })).total).toBe(0)
  })
})
