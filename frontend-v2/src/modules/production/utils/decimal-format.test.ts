import { describe, expect, it } from 'vitest'

import { factorSentence, formatDecimal } from './decimal-format'

describe('formatDecimal', () => {
  it('returns null for blank inputs so the cell can draw its own dash', () => {
    expect(formatDecimal(null)).toBeNull()
    expect(formatDecimal(undefined)).toBeNull()
    expect(formatDecimal('')).toBeNull()
  })

  it('trims trailing zeros of the fraction and groups thousands with vi-VN separators', () => {
    expect(formatDecimal('1.500000')).toBe('1,5')
    expect(formatDecimal('1234567.250')).toBe('1.234.567,25')
    expect(formatDecimal('24.000000')).toBe('24')
    expect(formatDecimal(1500.5)).toBe('1.500,5')
  })

  it('keeps every digit of a large decimal string (no float rounding)', () => {
    expect(formatDecimal('999999999999.999999')).toBe('999.999.999.999,999999')
    expect(formatDecimal('12345678901234567890.123456789')).toBe('12.345.678.901.234.567.890,123456789')
  })

  it('keeps the sign and never shows negative zero', () => {
    expect(formatDecimal('-0.5')).toBe('-0,5')
    expect(formatDecimal('-0.000')).toBe('0')
  })

  it('returns a non-numeric string unchanged instead of blanking the cell', () => {
    expect(formatDecimal('NH-001')).toBe('NH-001')
    expect(formatDecimal('***')).toBe('***')
  })

  it('handles exponent notation of a JS number', () => {
    expect(formatDecimal(1e-7)).toBe('0,0000001')
  })
})

describe('factorSentence', () => {
  it('builds the conversion sentence', () => {
    expect(factorSentence('thùng', '24.000000', 'chai')).toBe('1 thùng = 24 chai')
  })

  it('falls back to generic unit words instead of leaving blanks', () => {
    expect(factorSentence('', 1.5, null)).toBe('1 đơn vị bên họ = 1,5 đơn vị tồn')
  })

  it('returns null when the factor is blank', () => {
    expect(factorSentence('thùng', null, 'chai')).toBeNull()
  })
})
