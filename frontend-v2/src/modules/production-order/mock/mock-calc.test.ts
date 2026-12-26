import { beforeEach, describe, expect, it } from 'vitest'

import { ORDER_STATUS_DEFS } from '../config/order-status'
import { MOCK_TODAY } from './mock-catalog'
import { autoOrderStatus, effectiveOrderStatus, lineQuantities, orderWarning, requestBlockedStatuses, requestLineProgress, requestLineQty, requestStatus } from './mock-calc'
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
    expect(autoOrderStatus(order('DHSX00031'))).toBe(80)
    expect(autoOrderStatus(order('DHSX00032'))).toBe(20)
    expect(autoOrderStatus(order('DHSX00033'))).toBe(170)
    expect(autoOrderStatus(order('DHSX00040'))).toBe(40)
    expect(autoOrderStatus(order('DHSX00042'))).toBe(30)
    expect(autoOrderStatus(order('DHSX00043'))).toBe(10)
    //  Đơn có trạng thái chọn tay vẫn giữ trạng thái tự động bên dưới để Trả về tự động.
    expect(autoOrderStatus(order('DHSX00034'))).toBe(80)
    expect(effectiveOrderStatus(order('DHSX00034'))).toBe(120)
  })

  it('số lượng dòng: sản xuất gồm nhập thành phẩm, mẫu, dư; lần nhập đã hủy không tính', () => {
    const o49 = order('DHSX00049')
    expect(lineQuantities(o49, o49.lines[0])).toMatchObject({ qty_sent: 1000, qty_produced: 1060, qty_invoiced: 1000, qty_received: 1000, produce_label: 'over' })
    const o36 = order('DHSX00036')
    expect(lineQuantities(o36, o36.lines[0])).toMatchObject({ qty_produced: 3000, qty_received: 1500, qty_remaining: 0 })
    o36.receipts[1].is_cancelled = true
    expect(lineQuantities(o36, o36.lines[0]).qty_received).toBe(0)
  })

  it('cảnh báo trễ gửi đơn; đơn xong hoặc hủy thì không cảnh báo', () => {
    expect(orderWarning(order('DHSX00043'), MOCK_TODAY)).toEqual({ warning: 'late', delay_days: 11 })
    expect(orderWarning(order('DHSX00031'), MOCK_TODAY)).toEqual({ warning: null, delay_days: 2 })
    expect(orderWarning(order('DHSX00050'), MOCK_TODAY).warning).toBeNull()
    expect(orderWarning(order('DHSX00050'), '2026-12-28').warning).toBe('notice')
    expect(orderWarning(order('DHSX00046'), MOCK_TODAY).warning).toBeNull()
  })

  it('trạng thái yêu cầu tính theo đơn', () => {
    const db = getMockDb()
    expect(requestStatus(db, request('YCSX00012'))).toBe(40)
    //  YCSX00013: đơn 33 đã đóng, đơn 34 chưa đóng (Đủ điều kiện giao hàng) nên chưa xong.
    expect(requestStatus(db, request('YCSX00013'))).toBe(40)
    expect(requestStatus(db, request('YCSX00022'))).toBe(30)
    expect(requestStatus(db, request('YCSX00024'))).toBe(10)
    expect(requestStatus(db, request('YCSX00025'))).toBe(60)
  })

  it('yêu cầu Hoàn thành khi mọi dòng hết số chờ và mọi đơn đã đóng hoặc hủy (plan 15 điều 18)', () => {
    const db = getMockDb()
    order('DHSX00034').closed = true
    expect(requestStatus(db, request('YCSX00013'))).toBe(50)
    //  Dòng A đơn đã đóng, dòng B chưa lên đơn: vẫn Đang thực hiện.
    db.orders = db.orders.filter((o) => o.code !== 'DHSX00034')
    expect(requestStatus(db, request('YCSX00013'))).toBe(40)
  })

  it('đơn hủy đã có hàng về: số đã nhận vẫn tính, phần chưa nhận quay lại chờ lên đơn (điều 20)', () => {
    const db = getMockDb()
    const o36 = order('DHSX00036')
    o36.manual = { status: 180, reason: 'thử', by_name: 'Quản lý sản xuất', at: '2026-12-26' }
    const line = request('YCSX00014').lines[1]
    expect(requestLineProgress(db, line)).toMatchObject({ qty: 3000, qty_ordered: 1500, qty_received: 1500, qty_remaining: 1500 })
  })

  it('quy cách gõ trên dòng thắng quy cách danh mục (điều 27)', () => {
    const line = request('YCSX00012').lines[0]
    expect(requestLineQty(line)).toBe(5000)
    line.pack_size = 120
    expect(requestLineQty(line)).toBe(6000)
  })

  it('bỏ phần còn lại làm dòng hết số chờ', () => {
    const db = getMockDb()
    const line = request('YCSX00022').lines[0]
    expect(requestLineProgress(db, line).qty_remaining).toBe(500)
    line.skip = { qty: 500, reason: 'thử', by_name: 'Chuyên viên Sản xuất 1', at: '2026-12-26' }
    expect(requestLineProgress(db, line)).toMatchObject({ qty_remaining: 0, qty_skipped: 500 })
    expect(requestStatus(db, request('YCSX00022'))).toBe(40)
  })

  it('yêu cầu có đơn Tạm ngưng hiện Đang vướng; đơn đã hủy không tính', () => {
    const db = getMockDb()
    expect(requestBlockedStatuses(db, request('YCSX00019'))).toEqual([160])
    expect(requestBlockedStatuses(db, request('YCSX00012'))).toEqual([20])
  })
})
