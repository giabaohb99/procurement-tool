import { describe, expect, it } from 'vitest'

import { decimalEquals, formatDecimalInput, looksLikeThousandsSeparator, normalizeDecimal, normalizeDecimalDetailed, parseDecimalInput } from './decimal-text'

describe('normalizeDecimal', () => {
  it('số JSON ổn định, không dạng mũ', () => {
    expect(normalizeDecimal(0.1, 6)).toBe('0.1')
    expect(normalizeDecimal(1.0, 6)).toBe('1')
    expect(normalizeDecimal(0.000001, 6)).toBe('0.000001')
    expect(normalizeDecimal(1000000000000.0, 6)).toBe('1000000000000')
    expect(normalizeDecimal(100, 6)).toBe('100')
  })
  it('chuỗi giữ nguyên giá trị, bỏ số 0 thừa', () => {
    expect(normalizeDecimal('1.500000', 6)).toBe('1.5')
    expect(normalizeDecimal('0.000001', 6)).toBe('0.000001')
    expect(normalizeDecimal('100', 6)).toBe('100')
  })
  it('1e-07 ở 6 số lẻ ra 0 kèm cờ làm tròn (không im lặng)', () => {
    expect(normalizeDecimalDetailed(1e-7, 6)).toEqual({ value: '0', rounded: true })
    expect(normalizeDecimalDetailed(0.1, 6).rounded).toBe(false)
  })
  it('trống là null, 0 là "0"', () => {
    expect(normalizeDecimal(null, 6)).toBeNull()
    expect(normalizeDecimal(undefined, 6)).toBeNull()
    expect(normalizeDecimal('', 6)).toBeNull()
    expect(normalizeDecimal(0, 6)).toBe('0')
  })
})

describe('parseDecimalInput', () => {
  it('nhận dấu phẩy và dấu chấm', () => {
    expect(parseDecimalInput('1,5', 6)).toEqual({ value: '1.5' })
    expect(parseDecimalInput('1.5', 6)).toEqual({ value: '1.5' })
    expect(parseDecimalInput(',5', 6)).toEqual({ value: '0.5' })
    expect(parseDecimalInput('2,', 6)).toEqual({ value: '2' })
  })
  it('trống là null khác 0', () => {
    expect(parseDecimalInput('  ', 4)).toEqual({ value: null })
    expect(parseDecimalInput('0', 4)).toEqual({ value: '0' })
    expect(parseDecimalInput('0,00', 4)).toEqual({ value: '0' })
  })
  it('quá số lẻ hoặc ký tự lạ thì lỗi', () => {
    expect(parseDecimalInput('1,23456', 4)).toEqual({ error: 'Tối đa 4 số lẻ' })
    expect(parseDecimalInput('1,234', 2)).toEqual({ error: 'Tối đa 2 số lẻ' })
    expect(parseDecimalInput('1e5', 6).error).toBeTruthy()
    expect(parseDecimalInput('-1', 6).error).toBeTruthy()
    expect(parseDecimalInput('1,2,3', 6).error).toBeTruthy()
    expect(parseDecimalInput('.', 6).error).toBeTruthy()
  })
})

describe('decimalEquals / formatDecimalInput', () => {
  it('so theo giá trị chuẩn hóa, trống chỉ bằng trống', () => {
    expect(decimalEquals('1', '1.000000')).toBe(true)
    expect(decimalEquals('0.5', '0.50')).toBe(true)
    expect(decimalEquals(null, '0')).toBe(false)
    expect(decimalEquals(null, null)).toBe(true)
  })
  it('hiện dấu phẩy thập phân', () => {
    expect(formatDecimalInput('1.5')).toBe('1,5')
    expect(formatDecimalInput(null)).toBe('')
  })
})

describe('số 0 đầu (rà mã N2)', () => {
  it('bỏ số 0 đầu phần nguyên nhưng giữ 0, 0,5, 0.125', () => {
    expect(parseDecimalInput('007', 6)).toEqual({ value: '7' })
    expect(parseDecimalInput('00,5', 6)).toEqual({ value: '0.5' })
    expect(parseDecimalInput('000', 6)).toEqual({ value: '0' })
    expect(parseDecimalInput('0', 6)).toEqual({ value: '0' })
    expect(parseDecimalInput('0,5', 6)).toEqual({ value: '0.5' })
    expect(parseDecimalInput('0.125', 6)).toEqual({ value: '0.125' })
    expect(normalizeDecimal('007.50', 6)).toBe('7.5')
    expect(decimalEquals('007', '7')).toBe(true)
    expect(decimalEquals('05', '5')).toBe(true)
  })
})

describe('parseDecimalInput with groupThousands (duoc-CR-914)', () => {
  it('reads Vietnamese thousand groups as thousands', () => {
    expect(parseDecimalInput('1.000', 6, true)).toEqual({ value: '1000' })
    expect(parseDecimalInput(' 12.500 ', 4, true)).toEqual({ value: '12500' })
    expect(parseDecimalInput('1.234.567', 6, true)).toEqual({ value: '1234567' })
    expect(parseDecimalInput('1.234,5', 6, true)).toEqual({ value: '1234.5' })
  })
  it('still reads real fractions as fractions', () => {
    expect(parseDecimalInput('0.125', 6, true)).toEqual({ value: '0.125' })
    expect(parseDecimalInput('1.5', 6, true)).toEqual({ value: '1.5' })
    expect(parseDecimalInput('1,000', 6, true)).toEqual({ value: '1' })
    expect(parseDecimalInput('1.2345', 6, true)).toEqual({ value: '1.2345' })
  })
  it('rejects broken groups instead of guessing', () => {
    expect(parseDecimalInput('1.000.00', 6, true).error).toBeTruthy()
    expect(parseDecimalInput('1.000,5,5', 6, true).error).toBeTruthy()
  })
  it('keeps the dot as a decimal point for density boxes', () => {
    expect(parseDecimalInput('1.085', 4)).toEqual({ value: '1.085' })
  })
})

describe('looksLikeThousandsSeparator (rà mã N3)', () => {
  it('đúng một dấu chấm và ba chữ số sau nó', () => {
    expect(looksLikeThousandsSeparator('1.000')).toBe(true)
    expect(looksLikeThousandsSeparator('12.500')).toBe(true)
    expect(looksLikeThousandsSeparator('0.125')).toBe(false)
    expect(looksLikeThousandsSeparator('1.50')).toBe(false)
    expect(looksLikeThousandsSeparator('1,000')).toBe(false)
    expect(looksLikeThousandsSeparator('1.234.567')).toBe(false)
    expect(looksLikeThousandsSeparator('1.0000')).toBe(false)
  })
})
