import { describe, expect, it } from 'vitest'

import { formatPerUnit } from './format-per-unit'

describe('formatPerUnit', () => {
  it('ghi phần của thùng thành phân số 1/n', () => {
    expect(formatPerUnit(1 / 400)).toBe('1/400')
    expect(formatPerUnit(0.0025)).toBe('1/400')
    expect(formatPerUnit(2 / 24)).toBe('1/12')
    expect(formatPerUnit(0.01)).toBe('1/100')
    expect(formatPerUnit(0.041667)).toBe('1/24')   // 1/24 đã làm tròn 6 số lẻ
  })

  it('số nguyên và số không ra phân số 1/n thì ghi thập phân', () => {
    expect(formatPerUnit(1)).toBe('1')
    expect(formatPerUnit(2)).toBe('2')
    expect(formatPerUnit(0.015)).toBe('0,015')
    expect(formatPerUnit(0.6)).toBe('0,6')
  })

  it('định mức rất nhỏ giữ đủ số lẻ, không thành 0', () => {
    expect(formatPerUnit(0.00015)).toBe('0,00015')
  })

  it('trống, không hữu hạn thì rỗng', () => {
    expect(formatPerUnit(null)).toBe('')
    expect(formatPerUnit(undefined)).toBe('')
    expect(formatPerUnit(Number.NaN)).toBe('')
  })
})
