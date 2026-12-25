import { describe, expect, it } from 'vitest'

import type { LegalParty } from '../types/legal'
import { groupLegalParties } from './legal-party-groups'

const LABELS: Record<number, string> = { 1: 'Bên cho dùng tên', 2: 'Bên được dùng tên', 3: 'Bên đứng tên đăng ký', 9: 'Khác' }
let id = 0
const party = (role: number, name: string, over: Partial<LegalParty> = {}): LegalParty => ({
  id: ++id, party_role: role, party_role_label: LABELS[role], party_name: name, company_id: null, supplier_id: null, note: '', ...over,
})
const read = (parties: LegalParty[]) => groupLegalParties(parties).map((g) => [g.label, g.items.map((p) => p.party_name)])

describe('groupLegalParties', () => {
  it('lists who may use the name first and shows one line when the lender is also the registrant, ignoring letter case', () => {
    expect(read([party(1, 'CÔNG TY ADU VIỆT NAM'), party(3, 'Công ty  ADU Việt Nam '), party(2, 'DEGO')])).toEqual([
      ['Bên được dùng tên', ['DEGO']],
      ['Bên cho dùng tên và đứng tên đăng ký', ['CÔNG TY ADU VIỆT NAM']],
    ])
  })

  it('keeps both lines when the companies differ, even by accents only, or only some of them match', () => {
    expect(read([party(1, 'Hà Long'), party(3, 'Ha Long')])).toHaveLength(2)
    expect(read([party(1, 'A'), party(1, 'B'), party(3, 'A')])).toHaveLength(2)
  })

  it('never hides a note written on the registrant', () => {
    expect(read([party(1, 'A'), party(3, 'A', { note: 'giấy cũ' })])).toHaveLength(2)
  })

  it('handles an empty list and an unknown role', () => {
    expect(groupLegalParties([])).toEqual([])
    expect(read([party(9, 'X'), party(2, 'Y')]).map((g) => g[0])).toEqual(['Bên được dùng tên', 'Khác'])
  })
})
