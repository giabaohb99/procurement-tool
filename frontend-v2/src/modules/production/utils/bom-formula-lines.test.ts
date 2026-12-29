import { describe, expect, it } from 'vitest'

import type { BomSummary } from '../types/bom'
import { canOpenFormula, describeOtherSupplier, pickChildBom } from './bom-formula-lines'

const bom = (id: number, patch: Partial<BomSummary> = {}) =>
  ({ id, status: 3, is_default: true, processor_id: null, purpose: 1, company_id: null, replaces_bom_id: null, ...patch }) as BomSummary
const parent = { processor_id: 5, purpose: 1, company_id: null }

describe('pickChildBom', () => {
  it('prefers the parent processor, then the shared default', () => {
    expect(pickChildBom([bom(1), bom(2, { processor_id: 5 })], null, parent)?.id).toBe(2)
    expect(pickChildBom([bom(1), bom(2, { processor_id: 6 })], null, parent)?.id).toBe(1)
  })

  it('does not guess when only another processor, purpose, company, draft or non-default version exists', () => {
    const others = [
      bom(1, { processor_id: 6 }), bom(2, { purpose: 2 }), bom(3, { company_id: 9 }), bom(4, { status: 1 }), bom(5, { is_default: false }),
    ]
    expect(pickChildBom(others, null, parent)).toBeUndefined()
    expect(pickChildBom([], null, parent)).toBeUndefined()
  })

  it('takes the pinned version, following replacements when it is retired', () => {
    expect(pickChildBom([bom(1), bom(2, { is_default: false })], 2, parent)?.id).toBe(2)
    const chain = [bom(1), bom(2, { status: 4 }), bom(3, { status: 4, replaces_bom_id: 2 }), bom(4, { is_default: false, replaces_bom_id: 3 })]
    expect(pickChildBom(chain, 2, parent)?.id).toBe(4)
  })

  it('falls back to the default when the pin chain is broken, and survives a looped chain', () => {
    expect(pickChildBom([bom(1), bom(2, { status: 4 })], 2, parent)?.id).toBe(1)
    expect(pickChildBom([bom(1), bom(2, { status: 4, replaces_bom_id: 3 }), bom(3, { status: 4, replaces_bom_id: 2 })], 2, parent)?.id).toBe(1)
  })
})

describe('formula line text', () => {
  it('mentions the supplier only when it is not our side', () => {
    expect(describeOtherSupplier({ supplied_by: 1, supplied_by_label: 'Bên mình' })).toBe('')
    expect(describeOtherSupplier({ supplied_by: 0, supplied_by_label: 'Chưa ghi' })).toBe('')
    expect(describeOtherSupplier({ supplied_by: 3, supplied_by_label: 'Nơi gia công' })).toBe('Nơi gia công')
  })

  it('opens only semi-finished or pinned lines that have a code', () => {
    expect(canOpenFormula({ component_id: 1, component_bom_id: null, line_role: 8 })).toBe(true)
    expect(canOpenFormula({ component_id: 1, component_bom_id: 4, line_role: 1 })).toBe(true)
    expect(canOpenFormula({ component_id: null, component_bom_id: null, line_role: 8 })).toBe(false)
    expect(canOpenFormula({ component_id: 1, component_bom_id: null, line_role: 9 })).toBe(false)
  })
})
