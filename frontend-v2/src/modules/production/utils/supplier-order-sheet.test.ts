import { describe, expect, it } from 'vitest'

import type { OutsourceOrder } from '../types/outsource-order'
import { buildSupplierOrderSheet } from './supplier-order-sheet'

const order = {
  id: 1,
  code: 'LGC2612001',
  company_name: 'Công ty DEGO',
  supplier_name: 'NCC Gia công A',
  sent_at: '2026-12-08T09:00:00',
  created_at: '2026-12-07T09:00:00',
  product_code: 'TP01',
  product_name: 'Thành phẩm 01',
  formula: 'V2',
  color: 'Xanh',
  unit: 'Chai',
  carton_qty: 24,
  qty: 1002,
  qty_sample: 2,
  qty_carton: 41.75,
  due_date: '2026-12-30',
  //  Cột nội bộ — KHÔNG được ra giấy.
  note: 'Ghi chú nội bộ: giá vốn 12.000',
  progress_note: 'NCC chậm vì thiếu nhãn',
  cancel_reason: '',
  production_order_code: 'ITP07122601',
  materials: [
    {
      id: 1,
      material_code: 'CHAI01',
      material_name: 'Chai 500ml',
      unit: 'Cái',
      role: 'Chai',
      qty_per_unit: 1,
      supply_source: 1,
      supply_source_label: 'Công ty cấp',
      qty_required: 1002,
      qty_requested: 0,
      qty_transferred: 0,
      qty_consumed: 0,
      qty_remaining_transfer: 1002,
      qty_held: 0,
    },
  ],
} as unknown as OutsourceOrder

describe('buildSupplierOrderSheet', () => {
  it('đủ các trường NCC cần để sản xuất', () => {
    const sheet = buildSupplierOrderSheet(order, 'Tên pháp lý TP01')
    expect(sheet).toMatchObject({
      code: 'LGC2612001',
      supplierName: 'NCC Gia công A',
      orderDate: '08/12/2026',
      legalName: 'Tên pháp lý TP01',
      formula: 'V2',
      color: 'Xanh',
      cartonSpec: '24 Chai/thùng',
      dueDate: '30/12/2026',
    })
    expect(sheet.totalQty).toContain('gồm 2 mẫu')
    expect(sheet.materials).toEqual([
      { code: 'CHAI01', name: 'Chai 500ml', role: 'Chai', unit: 'Cái', qty: expect.any(String), source: 'Công ty cấp' },
    ])
  })

  it('KHÔNG mang cột nội bộ: ghi chú, diễn giải tiến độ, mã đơn sản xuất', () => {
    const text = JSON.stringify(buildSupplierOrderSheet(order, ''))
    expect(text).not.toContain('Ghi chú nội bộ')
    expect(text).not.toContain('giá vốn')
    expect(text).not.toContain('NCC chậm')
    expect(text).not.toContain('ITP07122601')
  })

  it('chưa gửi NCC thì ngày đơn là ngày lập; không có quy cách thùng thì để trống', () => {
    const sheet = buildSupplierOrderSheet({ ...order, sent_at: null, carton_qty: 0, qty_carton: null }, '')
    expect(sheet.orderDate).toBe('07/12/2026')
    expect(sheet.cartonSpec).toBe('')
    expect(sheet.cartons).toBe('')
  })

  it('không có mẫu thì không ghi "gồm 0 mẫu"', () => {
    expect(buildSupplierOrderSheet({ ...order, qty_sample: 0 }, '').totalQty).not.toContain('mẫu')
  })
})
