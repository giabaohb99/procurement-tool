import { describe, expect, it } from 'vitest'

import { serialEntryNote, serialLastMove, serialPlace, serialRoute } from './serial-display'

/** Màn Số seri (bao-CR-810, thiết kế 08 mục 3.6): chỗ đứng, lần đi gần nhất, lịch sử bằng lời thường. */
describe('serial display', () => {
  it('names the place only while the serial is in stock, without repeating the same name', () => {
    expect(serialPlace({ status: 1, site_name: 'Kho Nhà máy', warehouse_name: 'Hàng dùng được' })).toBe(
      'Kho Nhà máy · Hàng dùng được',
    )
    expect(serialPlace({ status: 1, site_name: 'Kho cũ', warehouse_name: 'Kho cũ' })).toBe('Kho cũ')
    expect(serialPlace({ status: 2, site_name: 'Kho Nhà máy', warehouse_name: 'Hàng dùng được' })).toBe('')
  })

  it('names a usable bin by its site only', () => {
    expect(serialPlace({ status: 1, site_name: 'Agama', warehouse_name: 'Hàng DEGO', warehouse_kind: 1 })).toBe('Agama')
    expect(serialPlace({ status: 1, site_name: 'Agama', warehouse_name: 'Lỗi', warehouse_kind: 3 })).toBe('Agama · Lỗi')
  })

  it('tells the last move with its date and partner when known', () => {
    expect(serialLastMove({ last_doc_code: 'PX00031', last_doc_date: '2026-12-18', last_partner_name: 'Đại lý X' })).toBe(
      'PX00031 ngày 18/12/2026, cho Đại lý X',
    )
    expect(serialLastMove({ last_doc_code: 'PN00002', last_doc_date: null, last_partner_name: null })).toBe('PN00002')
    expect(serialLastMove({ last_doc_code: null, last_doc_date: null, last_partner_name: null })).toBe('')
  })

  it('describes the route and the cancel state of a history entry', () => {
    expect(serialRoute({ from_warehouse_name: 'A', to_warehouse_name: 'B' })).toBe('A → B')
    expect(serialRoute({ from_warehouse_name: 'A', to_warehouse_name: null })).toBe('Từ A')
    expect(serialRoute({ from_warehouse_name: null, to_warehouse_name: 'B' })).toBe('Vào B')
    expect(serialEntryNote({ is_reversal: true, cancelled: false })).toBe('Phiếu hủy')
    expect(serialEntryNote({ is_reversal: false, cancelled: true })).toBe('Đã hủy')
    expect(serialEntryNote({ is_reversal: false, cancelled: false })).toBe('')
  })
})
