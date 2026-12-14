import { describe, expect, it } from 'vitest'

import { latenessText } from './lateness'

describe('latenessText', () => {
  it('dương là trễ, âm là sớm, 0 là đúng hạn', () => {
    expect(latenessText(3)).toBe('+3 ngày')
    expect(latenessText(-2)).toBe('Sớm 2 ngày')
    expect(latenessText(0)).toBe('Đúng hạn')
  })
  it('null / undefined / NaN để trống — lệnh chưa có hạn không phải "Đúng hạn"', () => {
    expect(latenessText(null)).toBe('')
    expect(latenessText(undefined)).toBe('')
    expect(latenessText(Number.NaN)).toBe('')
  })
})
