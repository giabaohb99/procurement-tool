import { describe, expect, it } from 'vitest'

import { averageLinePercent } from './progress-percent'

describe('averageLinePercent', () => {
  it('trung bình phần trăm từng dòng, dòng vượt chặn ở 100', () => {
    expect(averageLinePercent([{ done: 3000, total: 5000 }, { done: 800, total: 720 }])).toBe(80)
  })
  it('bỏ dòng tổng 0, không dòng nào thì null; số âm coi như 0', () => {
    expect(averageLinePercent([{ done: 5, total: 0 }])).toBeNull()
    expect(averageLinePercent([])).toBeNull()
    expect(averageLinePercent([{ done: -10, total: 100 }, { done: 50, total: 100 }])).toBe(25)
  })
  it('điều 28: mẫu số trừ phần đã bỏ; dòng bỏ hết không tính vào trung bình', () => {
    expect(averageLinePercent([{ done: 300, total: 1000, skipped: 400 }])).toBe(50)
    expect(averageLinePercent([{ done: 0, total: 500, skipped: 500 }, { done: 100, total: 100 }])).toBe(100)
    expect(averageLinePercent([{ done: 0, total: 500, skipped: 500 }])).toBeNull()
  })
})
