import { describe, expect, it } from 'vitest'

import { parseQcQty, validateQcSplit } from './qc-split'

describe('parseQcQty', () => {
  it('reads the default dot decimal as a decimal, not as a thousands separator', () => {
    //  Bản đầu bỏ hết dấu chấm nên `12.5` thành 125.
    expect(parseQcQty('12.5')).toBe(12.5)
    expect(parseQcQty('100')).toBe(100)
  })

  it('reads Vietnamese input with a comma decimal and dot thousands', () => {
    expect(parseQcQty('1.250,5')).toBe(1250.5)
    expect(parseQcQty('0,5')).toBe(0.5)
  })

  it('treats empty as zero and junk as NaN', () => {
    expect(parseQcQty('   ')).toBe(0)
    expect(parseQcQty('abc')).toBeNaN()
  })
})

describe('validateQcSplit', () => {
  it('accepts a full pass, a full fail, or a split up to the pending quantity', () => {
    expect(validateQcSplit(100, 0, 100)).toBe('')
    expect(validateQcSplit(0, 100, 100)).toBe('')
    expect(validateQcSplit(60, 30, 100)).toBe('')
  })

  it('refuses negative, empty, unreadable or too large splits', () => {
    expect(validateQcSplit(-1, 0, 100)).toBe('Số lượng không được âm.')
    expect(validateQcSplit(0, 0, 100)).toBe('Nhập số đạt hoặc số không đạt.')
    expect(validateQcSplit(Number.NaN, 0, 100)).toBe('Số lượng không hợp lệ.')
    expect(validateQcSplit(80, 30, 100)).toMatch(/vượt số đang chờ kiểm/)
  })
})
