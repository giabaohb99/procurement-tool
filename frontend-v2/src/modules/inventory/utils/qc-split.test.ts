import { describe, expect, it } from 'vitest'

import { validateQcSplit } from './qc-split'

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
