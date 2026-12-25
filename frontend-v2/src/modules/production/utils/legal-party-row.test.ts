import { describe, expect, it } from 'vitest'

import { buildPartyItems, emptyPartyRow, rowsFromParties, MAX_PARTY_ROWS } from './legal-party-row'

describe('legal party rows', () => {
  it('drops blank rows, keeps ids and trims text', () => {
    const rows = rowsFromParties([{ id: 4, party_role: 1, party_role_label: '', party_name: ' Công ty A ', company_id: null, supplier_id: null, note: '' }])
    const { items, error } = buildPartyItems([emptyPartyRow(), ...rows])
    expect(error).toBeNull()
    expect(items).toEqual([{ id: 4, party_role: 1, party_name: 'Công ty A', company_id: null, supplier_id: null, note: '' }])
  })

  it('accepts a row that only picked a company (server copies the name)', () => {
    expect(buildPartyItems([{ ...emptyPartyRow(), company_id: 3 }]).items).toHaveLength(1)
  })

  it('rejects a note-only row and a whitespace-only name', () => {
    expect(buildPartyItems([{ ...emptyPartyRow(), note: 'x' }]).error).toMatch(/Dòng 1: chưa chọn công ty, đơn vị/)
    expect(buildPartyItems([{ ...emptyPartyRow(), party_name: '   ', note: 'x' }]).error).toMatch(/Dòng 1/)
    expect(buildPartyItems([{ ...emptyPartyRow(), party_name: '   ' }]).items).toEqual([])
  })

  it('rejects text over 255 characters and more than 50 rows', () => {
    expect(buildPartyItems([{ ...emptyPartyRow(), party_name: 'x'.repeat(256) }]).error).toMatch(/tối đa 255/)
    const many = Array.from({ length: MAX_PARTY_ROWS + 1 }, (_, i) => ({ ...emptyPartyRow(), party_name: `B${i}` }))
    expect(buildPartyItems(many).error).toMatch(/Tối đa 50/)
  })
})
