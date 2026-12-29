import { describe, expect, it } from 'vitest'

import { getBomValidityState } from './bom-validity'

const bom = (valid_from: string | null, valid_to: string | null, status = 3) => ({ status, valid_from, valid_to })
const TODAY = '2026-12-28'

describe('getBomValidityState', () => {
  it('counts the last day as still valid', () => {
    expect(getBomValidityState(bom(null, '2026-12-28'), TODAY)).toBeNull()
    expect(getBomValidityState(bom(null, '2026-12-27'), TODAY)).toBe('expired')
  })

  it('flags an active bom whose start day has not come', () => {
    expect(getBomValidityState(bom('2026-12-29', null), TODAY)).toBe('upcoming')
    expect(getBomValidityState(bom('2026-12-28', null), TODAY)).toBeNull()
  })

  it('says nothing for drafts, retired boms and boms without dates', () => {
    expect(getBomValidityState(bom(null, '2020-01-01', 1), TODAY)).toBeNull()
    expect(getBomValidityState(bom(null, '2020-01-01', 4), TODAY)).toBeNull()
    expect(getBomValidityState(bom(null, null), TODAY)).toBeNull()
  })
})
