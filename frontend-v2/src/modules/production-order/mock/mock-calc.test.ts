import { beforeEach, describe, expect, it } from 'vitest'

import { ORDER_STATUS_DEFS } from '../config/order-status'
import { MOCK_TODAY } from './mock-catalog'
import { autoOrderStatus, effectiveOrderStatus, lineQuantities, orderWarning, requestBlockedStatuses, requestStatus } from './mock-calc'
import { getMockDb, resetMockDb } from './mock-db'

const order = (code: string) => {
  const found = getMockDb().orders.find((o) => o.code === code)
  if (!found) throw new Error(code)
  return found
}
const request = (code: string) => {
  const found = getMockDb().requests.find((r) => r.code === code)
  if (!found) throw new Error(code)
  return found
}

beforeEach(() => resetMockDb())

describe('dữ liệu mẫu Đơn hàng sản xuất', () => {
  it('phủ đủ 18 trạng thái', () => {
    const shown = new Set(getMockDb().orders.map(effectiveOrderStatus))
    expect([...shown].sort((a, b) => a - b)).toEqual(ORDER_STATUS_DEFS.map((d) => d.code))
  })

  it('trạng thái tự động theo luật plan 5.1', () => {
    expect(autoOrderStatus(order('ĐHSX-0031'))).toBe(80)
    expect(autoOrderStatus(order('ĐHSX-0032'))).toBe(20)
    expect(autoOrderStatus(order('ĐHSX-0033'))).toBe(170)
    expect(autoOrderStatus(order('ĐHSX-0040'))).toBe(40)
    expect(autoOrderStatus(order('ĐHSX-0042'))).toBe(30)
    expect(autoOrderStatus(order('ĐHSX-0043'))).toBe(10)
    //  Đơn có trạng thái chọn tay vẫn giữ trạng thái tự động bên dưới để Trả về tự động.
    expect(autoOrderStatus(order('ĐHSX-0034'))).toBe(80)
    expect(effectiveOrderStatus(order('ĐHSX-0034'))).toBe(120)
  })

  it('số lượng dòng: sản xuất gồm nhập thành phẩm, mẫu, dư; lần nhập đã hủy không tính', () => {
    const o49 = order('ĐHSX-0049')
    expect(lineQuantities(o49, o49.lines[0])).toMatchObject({ qty_sent: 1000, qty_produced: 1060, qty_invoiced: 1000, qty_received: 1000, produce_label: 'over' })
    const o36 = order('ĐHSX-0036')
    expect(lineQuantities(o36, o36.lines[0])).toMatchObject({ qty_produced: 3000, qty_received: 1500, qty_remaining: 0 })
    o36.receipts[1].is_cancelled = true
    expect(lineQuantities(o36, o36.lines[0]).qty_received).toBe(0)
  })

  it('cảnh báo trễ gửi đơn; đơn xong hoặc hủy thì không cảnh báo', () => {
    expect(orderWarning(order('ĐHSX-0043'), MOCK_TODAY)).toEqual({ warning: 'late', delay_days: 11 })
    expect(orderWarning(order('ĐHSX-0031'), MOCK_TODAY)).toEqual({ warning: null, delay_days: 2 })
    expect(orderWarning(order('ĐHSX-0050'), MOCK_TODAY).warning).toBeNull()
    expect(orderWarning(order('ĐHSX-0050'), '2026-12-28').warning).toBe('notice')
    expect(orderWarning(order('ĐHSX-0046'), MOCK_TODAY).warning).toBeNull()
  })

  it('trạng thái yêu cầu tính theo đơn', () => {
    const db = getMockDb()
    expect(requestStatus(db, request('YCSX-00012'))).toBe(40)
    expect(requestStatus(db, request('YCSX-00013'))).toBe(50)
    expect(requestStatus(db, request('YCSX-00022'))).toBe(30)
    expect(requestStatus(db, request('YCSX-00024'))).toBe(10)
    expect(requestStatus(db, request('YCSX-00025'))).toBe(60)
  })

  it('yêu cầu có đơn Tạm ngưng hiện Đang vướng; đơn đã hủy không tính', () => {
    const db = getMockDb()
    expect(requestBlockedStatuses(db, request('YCSX-00019'))).toEqual([160])
    expect(requestBlockedStatuses(db, request('YCSX-00012'))).toEqual([20])
  })
})
