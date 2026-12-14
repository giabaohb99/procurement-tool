import { describe, expect, it } from 'vitest'

import { summarizeCheckData } from './check-data'

describe('summarizeCheckData', () => {
  it('rỗng / null / mảng ở gốc thì chuỗi rỗng', () => {
    expect(summarizeCheckData(null)).toBe('')
    expect(summarizeCheckData({})).toBe('')
    expect(summarizeCheckData([] as unknown as Record<string, unknown>)).toBe('')
  })
  it('bỏ giá trị rỗng, đổi đúng sai thành Có / Không, đối tượng lồng ghi "…"', () => {
    expect(summarizeCheckData({ so_phieu: 'PDG01', da_ky: true, ghi_chu: '', chi_tiet: { a: 1 } })).toBe(
      'so_phieu: PDG01 · da_ky: Có · chi_tiet: …',
    )
  })
  it('quá 4 khóa thì cắt và ghi số còn lại', () => {
    expect(summarizeCheckData({ a: 1, b: 2, c: 3, d: 4, e: 5, f: 6 })).toBe('a: 1 · b: 2 · c: 3 · d: 4 +2')
  })
})
