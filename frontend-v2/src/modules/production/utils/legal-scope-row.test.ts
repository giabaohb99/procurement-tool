import { describe, expect, it } from 'vitest'

import { buildScopeItems, clearScopeTarget, emptyScopeRow, rowsFromScopes, scopeKindOf, withScopeRef, MAX_SCOPE_ROWS } from './legal-scope-row'
import type { LegalScope } from '../types/legal'

const scope = (over: Partial<LegalScope>): LegalScope => ({
  id: 1, brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: 0, relation_type_label: '', note: '', ...over,
})

describe('legal scope rows', () => {
  it('drops a fully blank row but keeps the id of an existing row so the server diff edits it', () => {
    const rows = [emptyScopeRow(), ...rowsFromScopes([scope({ id: 9, brand_id: 3, brand_name: 'X' })])]
    const { items, error } = buildScopeItems(rows)
    expect(error).toBeNull()
    expect(items).toEqual([{ id: 9, brand_id: 3, company_id: null, supplier_id: null, product_id: null, relation_type: 0, note: '' }])
  })

  it('rejects a row holding two kinds before sending (server answers 400 for it)', () => {
    const row = { ...rowsFromScopes([scope({ brand_id: 1, product_id: 2 })])[0] }
    expect(scopeKindOf(row)).toBe('multi')
    expect(buildScopeItems([row]).error).toMatch(/Dòng 1: chỉ được chọn MỘT/)
  })

  it('rejects a note-only row instead of dropping the note silently', () => {
    expect(buildScopeItems([{ ...emptyScopeRow(), note: 'ghi chú' }]).error).toMatch(/Dòng 1: chưa chọn/)
  })

  it('rejects a row whose kind was picked but whose target was not (no silent drop)', () => {
    expect(buildScopeItems([{ ...emptyScopeRow(), kind: 'supplier' }]).error).toBe('Dòng 1: chưa chọn nơi gia công')
  })

  it('rejects the same target twice and names both row numbers', () => {
    const a = withScopeRef(emptyScopeRow(), 'brand', 5, 'A')
    const b = withScopeRef(emptyScopeRow(), 'brand', 5, 'A')
    expect(buildScopeItems([a, b]).error).toBe('Dòng 2 trùng dòng 1')
  })

  it('same id in two different kinds is NOT a duplicate (brand 5 and product 5)', () => {
    const a = withScopeRef(emptyScopeRow(), 'brand', 5, 'A')
    const b = withScopeRef(emptyScopeRow(), 'product', 5, 'B')
    expect(buildScopeItems([a, b]).items).toHaveLength(2)
  })

  it('relation only survives on a processor row; changing the kind clears it', () => {
    const sup = { ...withScopeRef(emptyScopeRow(), 'supplier', 7, 'NGC'), relation_type: 4 }
    expect(buildScopeItems([sup]).items[0].relation_type).toBe(4)
    expect(withScopeRef(sup, 'brand', 2, 'B').relation_type).toBe(0)
    expect(clearScopeTarget(sup).supplier_id).toBeNull()
    expect(buildScopeItems([{ ...withScopeRef(emptyScopeRow(), 'brand', 1, 'B'), relation_type: 3 }]).error).toMatch(/quan hệ chỉ dùng/)
  })

  it('caps the note and the row count (a hacker pasting 500 rows)', () => {
    expect(buildScopeItems([{ ...withScopeRef(emptyScopeRow(), 'brand', 1, 'B'), note: 'x'.repeat(256) }]).error).toMatch(/tối đa 255/)
    const many = Array.from({ length: MAX_SCOPE_ROWS + 1 }, (_, i) => withScopeRef(emptyScopeRow(), 'product', i + 1, `P${i}`))
    expect(buildScopeItems(many).error).toMatch(/Tối đa 200/)
  })

  it('empty list is valid and means no restriction (server clears every scope row)', () => {
    expect(buildScopeItems([])).toEqual({ items: [], error: null })
  })

  it('falls back to #id when an older server sends no names (BE-9 missing)', () => {
    expect(rowsFromScopes([scope({ supplier_id: 11 })])[0].label).toBe('#11')
    expect(rowsFromScopes([scope({ product_id: 12 })])[0].label).toBe('#12')
  })
})
