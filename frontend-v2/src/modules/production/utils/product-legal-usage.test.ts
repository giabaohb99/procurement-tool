import { describe, expect, it } from 'vitest'

import { ITEM_ROLE_CODE as ROLE } from '@/shared/constants/statuses'
import { describeLegalUsage, hasLegalSection } from './product-legal-usage'

const packaging = (item_group?: string) => ({ item_role: ROLE.PACKAGING, item_group })

describe('describeLegalUsage', () => {
  it('asks for the missing name only on finished goods', () => {
    expect(describeLegalUsage({ item_role: ROLE.FINISHED })).toMatchObject({ isMissing: true, emptyTitle: 'Chưa gắn tên pháp lý, cần bổ sung' })
    expect(describeLegalUsage({ item_role: ROLE.FINISHED, legal_name_id: 5, legal_name: 'ABASBA 50EC' })).toMatchObject({ isMissing: false, summary: 'ABASBA 50EC' })
    for (const role of [ROLE.UNCLASSIFIED, ROLE.PACKAGING, ROLE.MATERIAL, ROLE.SEMI_FINISHED]) expect(describeLegalUsage({ item_role: role }).isMissing).toBe(false)
  })

  it('says how each kind of goods uses the name', () => {
    const named = { legal_name_id: 5, legal_name: 'ABASBA 50EC' }
    expect(describeLegalUsage({ ...packaging('Nhãn Thùng'), ...named })).toMatchObject({ nameLabel: 'Nhãn này in tên', summary: 'In tên ABASBA 50EC' })
    expect(describeLegalUsage({ ...packaging('Hộp'), ...named }).nameLabel).toBe('Hộp này in tên')
    expect(describeLegalUsage({ item_role: ROLE.SEMI_FINISHED, ...named })).toMatchObject({ nameLabel: 'Ruột này làm theo tên', summary: 'Làm theo tên ABASBA 50EC' })
  })
})

describe('hasLegalSection', () => {
  it('hides the section for goods that carry no registered name', () => {
    for (const group of ['Nắp', 'Chai', 'Chai Pet', 'Thùng', 'Thùng carton 5 lớp', 'Can', 'Xô', 'Cóc', 'Lon', 'Seal', 'Bồn', 'Băng keo', 'Màng co nhiệt']) expect(hasLegalSection(packaging(group)), group).toBe(false)
    expect(hasLegalSection({ item_role: ROLE.MATERIAL, item_group: 'NL' })).toBe(false)
    expect(hasLegalSection({ item_role: ROLE.FEE_SERVICE })).toBe(false)
  })

  it('keeps it for printed packaging, including labels whose group also names a carton', () => {
    for (const group of ['Nhãn', 'Nhãn Thùng', 'Nhãn Phụ', 'Nhãn Decal', 'Hộp', 'Tem', 'Túi', 'Bao', 'NDT']) expect(hasLegalSection(packaging(group)), group).toBe(true)
  })

  it('does not guess when the kind is unknown', () => {
    expect(hasLegalSection({})).toBe(true)
    expect(hasLegalSection({ item_role: ROLE.UNCLASSIFIED, item_group: 'Nắp' })).toBe(true)
    for (const group of [undefined, '', 'Bao bì', 'Loại mới']) expect(hasLegalSection(packaging(group))).toBe(true)
  })

  it('still shows a cap that already has a name or a manual mark, so it can be cleaned up', () => {
    expect(hasLegalSection({ ...packaging('Nắp'), legal_name_id: 5 })).toBe(true)
    expect(hasLegalSection({ ...packaging('Nắp'), legal_status: 2 })).toBe(true)
    expect(hasLegalSection({ ...packaging('Nắp'), legal_name_id: null, legal_status: 0, legal_name: 'chữ cũ' })).toBe(false)
  })
})
