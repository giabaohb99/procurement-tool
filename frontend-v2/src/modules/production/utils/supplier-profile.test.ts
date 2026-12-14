import { describe, expect, it } from 'vitest'

import type { SupplierProductionProfile } from '../types/production-order'
import { MAX_HOLIDAYS, addHoliday, toProfileInput } from './supplier-profile'

const EXAMPLE: SupplierProductionProfile = {
  supplier_id: 1,
  lead_days_own_materials: -3,
  lead_days_supplier_btp: 7.8,
  lead_days_all_supplier: 9999,
  tolerance_pct: 150,
  require_materials_before_send: true,
  qc_before_stock: false,
  warehouse_code: '  KHO_NCC ',
  holidays: ['2026-12-31', 'rác', '2026-12-25', '2026-12-31'],
  notice_days: 99,
  working_hours: ' 8-17 ',
  note: '',
}

describe('supplier-profile', () => {
  it('addHoliday bỏ trùng, bỏ chuỗi không phải ngày, xếp tăng dần', () => {
    expect(addHoliday(['2026-12-31'], '2026-12-25')).toEqual(['2026-12-25', '2026-12-31'])
    expect(addHoliday(['2026-12-31'], '2026-12-31')).toEqual(['2026-12-31'])
    expect(addHoliday([], '31/12/2026')).toEqual([])
    expect(addHoliday([], '')).toEqual([])
  })
  it('đầy trần 120 ngày thì không thêm nữa', () => {
    const full = Array.from({ length: MAX_HOLIDAYS }, (_, i) => `2026-01-01`.replace('01-01', `${String(1 + Math.floor(i / 28)).padStart(2, '0')}-${String(1 + (i % 28)).padStart(2, '0')}`))
    expect(full).toHaveLength(MAX_HOLIDAYS)
    expect(addHoliday(full, '2027-01-01')).toHaveLength(MAX_HOLIDAYS)
  })
  it('toProfileInput kẹp số ngày âm / lẻ / quá trần và dung sai ngoài 0…100', () => {
    const out = toProfileInput(EXAMPLE)
    expect(out).toMatchObject({
      lead_days_own_materials: 0,
      lead_days_supplier_btp: 7,
      lead_days_all_supplier: 365,
      tolerance_pct: 100,
      warehouse_code: 'KHO_NCC',
      holidays: ['2026-12-25', '2026-12-31'],
      notice_days: 60,
      working_hours: '8-17',
    })
    expect(out).not.toHaveProperty('supplier_id')
    expect(out).not.toHaveProperty('exists')
    //  Máy chủ cũ chưa trả cờ trừ theo thùng chẵn → gửi lên là tắt, không gửi undefined.
    expect(out.consume_whole_packs).toBe(false)
    expect(toProfileInput({ ...EXAMPLE, consume_whole_packs: true }).consume_whole_packs).toBe(true)
  })
})
