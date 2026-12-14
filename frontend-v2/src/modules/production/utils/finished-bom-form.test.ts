import { describe, expect, it } from 'vitest'

import type { FinishedBomLine } from '../types/finished-bom'
import {
  MAX_BOM_LINES,
  emptyBomLine,
  parseQty,
  toBomInputLines,
  toBomPayload,
  validateBomLines,
} from './finished-bom-form'

const line = (code: string, qty: string) => ({ ...emptyBomLine(), material_code: code, qty_per_unit: qty })

describe('parseQty', () => {
  it('nhận dấu phẩy, dấu chấm, khoảng trắng', () => {
    expect(parseQty('0,015')).toBe(0.015)
    expect(parseQty(' 0.0025 ')).toBe(0.0025)
  })
  it('0, âm, chữ là NaN', () => {
    expect(parseQty('0')).toBeNaN()
    expect(parseQty('-1')).toBeNaN()
    expect(parseQty('abc')).toBeNaN()
    expect(parseQty('')).toBeNaN()
  })
})

describe('validateBomLines', () => {
  it('hợp lệ thì null', () => {
    expect(validateBomLines([line('NTN0001', '1'), line('THC0228', '0,0025')], 'HH0001')).toBeNull()
  })
  it('chặn rỗng, quá trần, thiếu mã, lặp (không phân biệt hoa thường), chính mã thành phẩm', () => {
    expect(validateBomLines([], 'HH0001')).toMatch(/ít nhất một dòng/)
    expect(validateBomLines(Array.from({ length: MAX_BOM_LINES + 1 }, (_, i) => line(`M${i}`, '1')), 'HH')).toMatch(
      /tối đa/,
    )
    expect(validateBomLines([line('', '1')], 'HH0001')).toBe('Dòng 1: chọn mã vật tư')
    expect(validateBomLines([line('NTN0001', '1'), line('ntn0001', '1')], 'HH0001')).toMatch(/Dòng 2: mã ntn0001 bị lặp/)
    expect(validateBomLines([line('hh0001', '1')], 'HH0001')).toMatch(/chính mã thành phẩm/)
  })
  it('chặn số dùng sai và quá 6 số lẻ', () => {
    expect(validateBomLines([line('NTN0001', '0')], 'HH0001')).toMatch(/lớn hơn 0/)
    expect(validateBomLines([line('NTN0001', '0,0000001')], 'HH0001')).toMatch(/6 số lẻ/)
  })
})

describe('toBomInputLines / toBomPayload', () => {
  it('số dùng chưa tính được thành ô trống; gửi đi đổi phẩy ra chấm và cắt khoảng trắng', () => {
    const read: FinishedBomLine = {
      material_code: 'BTPR0001', material_name: '', material_id: 1, role: 1, role_label: '', qty_per_unit: null,
      unit: 'Kg', supply_source: 2, supply_source_label: '', note: '',
    }
    const [input] = toBomInputLines([read])
    expect(input.qty_per_unit).toBe('')
    const payload = toBomPayload('  ghi chú ', [{ ...input, qty_per_unit: ' 0,015 ', material_code: ' BTPR0001 ' }])
    expect(payload).toEqual({
      note: 'ghi chú',
      lines: [{ material_code: 'BTPR0001', role: 1, qty_per_unit: '0.015', unit: 'Kg', supply_source: 2, note: '' }],
    })
  })
})
