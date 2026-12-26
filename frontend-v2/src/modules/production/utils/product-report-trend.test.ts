import { describe, expect, it } from 'vitest'

import { describeChange } from './product-report-trend'

const point = (day: string, affected: number) => ({ day, scanned: 6000, affected })

describe('describeChange (duoc-CR-916)', () => {
  it('has nothing to compare before two days are recorded', () => {
    expect(describeChange([])).toBeNull()
    expect(describeChange([point('2026-12-26', 5020)])).toBeNull()
  })

  it('reads fewer missing products as good news', () => {
    expect(describeChange([point('2026-12-26', 5020), point('2026-12-27', 9999), point('2027-01-02', 3900)])).toEqual({ text: 'Giảm 1.120 mã so với ngày 26/12', tone: 'good' })
  })

  it('reads more missing products as bad news, and no change as neither', () => {
    expect(describeChange([point('2026-12-26', 0), point('2026-12-27', 1)])).toEqual({ text: 'Tăng 1 mã so với ngày 26/12', tone: 'bad' })
    expect(describeChange([point('2026-12-26', 7), point('2026-12-27', 7)])?.tone).toBe('same')
  })
})
