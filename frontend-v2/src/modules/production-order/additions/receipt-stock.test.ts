import { describe, expect, it } from 'vitest'

import type { ReceiptKind } from '../types/production-receipt'
import { lotSpots, placeTotal, sitesOf, siteTotals } from './receipt-stock'

const LABEL: Record<number, string> = { 4: 'Kho NGC / Dùng được -> Kho Dr. Xanh / Dùng được', 5: 'Kho Dr. Xanh / Dùng được -> Kho NGC / Dùng được' }
const row = (kind: ReceiptKind, qty: number, lot_no = '', warehouse_label = LABEL[kind] ?? 'Kho NGC / Dùng được') => ({ id: 1, order_line_id: 1, kind, posted_qty: String(qty), lot_no, warehouse_label })
const trip = (qty: number, lot: string) => ({ id: 'a', orderId: 1, lineId: 1, date: '', qty, lot, vehicle: '', driver: '' })
const move = (qty: number, lot: string) => ({ docId: 1, code: 'PC1', orderId: 1, lineId: 1, date: '', qty, lot, from: 'Kho Dr. Xanh', to: 'Kho phụ' })
const goods = (items: ReturnType<typeof row>[], extra = {}) => ({ items, trips: [], moves: [], ...extra })

describe('hàng đang ở đâu', () => {
  it('nhập, đưa về kho, trả hàng, giao thương hiệu: mỗi chỗ còn đúng số, cộng lại bằng số đã làm', () => {
    const spots = siteTotals(goods([row(5, 20, 'A'), row(4, 300, 'A'), row(1, 500, 'A')], { trips: [trip(80, 'A')] }), 1)
    expect((['processor', 'company', 'brand'] as const).map((place) => placeTotal(spots, place))).toEqual([220, 200, 80])
  })
  it('chuyển sang kho công ty khác: tách đúng từng kho', () => {
    const [lot] = lotSpots(goods([row(4, 300, 'A'), row(1, 300, 'A')], { moves: [move(120, 'A')] }), 1)
    expect(lot).toEqual({ lot: 'A', spots: [{ place: 'company', site: 'Kho Dr. Xanh', qty: 180 }, { place: 'company', site: 'Kho phụ', qty: 120 }] })
  })
  it('phiếu đã hủy (sổ còn 0) và sản phẩm khác không tính', () => {
    expect(siteTotals(goods([row(1, 0, 'A'), { ...row(1, 90), order_line_id: 2 }]), 1)).toEqual([])
  })
  it('chuyển mà không ghi lô thì trừ vào lô nhập trước, tổng vẫn đúng', () => {
    const lots = lotSpots(goods([row(4, 150), row(1, 200, 'B'), row(1, 100, 'A')]), 1)
    expect(lots.map(({ lot, spots }) => [lot, placeTotal(spots, 'processor')])).toEqual([['A', 0], ['B', 150], ['', 0]])
  })
  it('tách tên kho từ nhãn', () => {
    expect(sitesOf('Kho A / Dùng được -> Kho B / Lỗi')).toEqual({ from: 'Kho A', to: 'Kho B' })
    expect(sitesOf('Kho A / Dùng được')).toEqual({ from: '', to: 'Kho A' })
  })
})
