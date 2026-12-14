import { describe, expect, it } from 'vitest'

import { SUB_KIND, SUB_KIND_ORDER, SUB_KIND_STYLE, subKindStyle } from './sub-warehouse-kind-style'

describe('sub-warehouse-kind-style', () => {
  it('follows plan 2.3: held and scrap are not counted, only usable stock is usable', () => {
    const counted = SUB_KIND_ORDER.filter((k) => SUB_KIND_STYLE[k].countsInTotal)
    expect(counted).toEqual([SUB_KIND.USABLE, SUB_KIND.PENDING_QC, SUB_KIND.DEFECT])
    expect(SUB_KIND_ORDER.filter((k) => SUB_KIND_STYLE[k].usable)).toEqual([SUB_KIND.USABLE])
    expect(SUB_KIND_STYLE[SUB_KIND.HELD].hasValue).toBe(false)
    expect(SUB_KIND_STYLE[SUB_KIND.SCRAP].hasValue).toBe(true)
  })

  it('gives every kind its own colour', () => {
    const classes = Object.values(SUB_KIND_STYLE).map((s) => s.badgeClass)
    expect(new Set(classes).size).toBe(classes.length)
  })

  it('reads numeric strings and returns null for unknown or empty kinds', () => {
    expect(subKindStyle('3')?.label).toBe('Lỗi')
    expect(subKindStyle('system')?.label).toBe('Kho hệ thống')
    expect(subKindStyle(9)).toBeNull()
    expect(subKindStyle(0)).toBeNull()
    expect(subKindStyle(null)).toBeNull()
    expect(subKindStyle(undefined)).toBeNull()
  })
})
