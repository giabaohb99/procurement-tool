import { describe, expect, it } from 'vitest'

import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { getActiveBomEditState, getBomActions, getBomEditActions, isBomScopeLocked } from './bom-actions'

const all = () => true
const none = () => false
const only = (...keys: string[]) => (entity: string, action: string) => keys.includes(`${entity}.${action}`)
const bom = (status: number, is_default = false) => ({ status, is_default })

describe('getBomActions', () => {
  it('Nháp và Chờ duyệt đều có Lên hiệu lực', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.DRAFT), only('bom.approve'))).toEqual(['activate'])
    expect(getBomActions(bom(BOM_STATUS_CODE.PENDING), only('bom.approve'))).toEqual(['activate'])
  })
  it('Hiệu lực chưa mặc định có Đặt mặc định và Hết hiệu lực', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.ACTIVE), only('bom.approve'))).toEqual(['setDefault', 'retire'])
  })
  it('Hiệu lực đã mặc định không có Đặt mặc định', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.ACTIVE, true), only('bom.approve'))).toEqual(['retire'])
  })
  it('Hết hiệu lực chỉ còn Xuất Excel', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.RETIRED), all)).toEqual(['export'])
  })
  it('Xuất Excel cần cả bom.read lẫn bom.export', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.RETIRED), only('bom.export'))).toEqual([])
    expect(getBomActions(bom(BOM_STATUS_CODE.RETIRED), only('bom.read'))).toEqual([])
    expect(getBomActions(bom(BOM_STATUS_CODE.RETIRED), only('bom.read', 'bom.export'))).toEqual(['export'])
  })
  it('thiếu bom.approve thì không có nút vòng đời', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.DRAFT), only('bom.read'))).toEqual([])
    expect(getBomActions(bom(BOM_STATUS_CODE.ACTIVE), none)).toEqual([])
  })
  it('trạng thái lạ 0 và 99 không có nút nào kể cả đủ quyền', () => {
    expect(getBomActions(bom(0), all)).toEqual([])
    expect(getBomActions(bom(99), all)).toEqual([])
  })
})

describe('getBomEditActions', () => {
  const s = (status: number) => ({ status })
  it('draft: edit and delete follow bom.write and bom.delete', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.DRAFT), only('bom.write', 'bom.delete'))).toEqual(['edit', 'delete'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.DRAFT), only('bom.write'))).toEqual(['edit'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.DRAFT), only('bom.read', 'bom.approve'))).toEqual([])
  })
  it('pending: editable but not deletable', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.PENDING), all)).toEqual(['edit'])
  })
  it('active and free: one direct edit replaces both the note edit and the draft revision', () => {
    const free = { status: BOM_STATUS_CODE.ACTIVE, in_production: false }
    expect(getBomEditActions(free, all)).toEqual(['edit'])
    expect(getBomEditActions(free, only('bom.write', 'bom.approve'))).toEqual(['edit'])
    expect(getBomEditActions(free, only('bom.write', 'bom.create'))).toEqual(['editMeta', 'revise'])
    expect(getBomEditActions(free, only('bom.create', 'bom.approve'))).toEqual(['revise'])
    expect(getBomEditActions({ ...free, in_production: true }, all)).toEqual(['editMeta', 'revise'])
  })
  it('active but not known to be free: revise (bom.create) and the separate note/valid-to edit (bom.write), never line edit or delete', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.ACTIVE), all)).toEqual(['editMeta', 'revise'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.ACTIVE), only('bom.write', 'bom.delete'))).toEqual(['editMeta'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.ACTIVE), only('bom.create'))).toEqual(['revise'])
  })
  it('retired: only the note edit with bom.write; unknown statuses have no edit action', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.RETIRED), all)).toEqual(['editMeta'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.RETIRED), only('bom.read'))).toEqual([])
    expect(getBomEditActions(s(0), all)).toEqual([])
    expect(getBomEditActions(s(99), none)).toEqual([])
  })
  it('replacement and active boms lock the scope fields', () => {
    const { DRAFT, ACTIVE } = BOM_STATUS_CODE
    expect(isBomScopeLocked({ status: DRAFT, replaces_bom_id: 4 })).toBe(true)
    expect(isBomScopeLocked({ status: DRAFT, replaces_bom_id: null })).toBe(false)
    expect(isBomScopeLocked({ status: ACTIVE, replaces_bom_id: null })).toBe(true)
  })
})

describe('getActiveBomEditState', () => {
  const { ACTIVE, DRAFT, RETIRED } = BOM_STATUS_CODE
  it('needs both write and approve on an active version', () => {
    expect(getActiveBomEditState({ status: ACTIVE, in_production: false }, all)).toBe('editable')
    expect(getActiveBomEditState({ status: ACTIVE, in_production: false }, only('bom.write'))).toBe('none')
    expect(getActiveBomEditState({ status: ACTIVE, in_production: false }, only('bom.approve'))).toBe('none')
  })
  it('stays locked when in production or when the server did not say', () => {
    expect(getActiveBomEditState({ status: ACTIVE, in_production: true }, all)).toBe('in-production')
    expect(getActiveBomEditState({ status: ACTIVE }, all)).toBe('in-production')
  })
  it('never applies to other statuses', () => {
    for (const status of [DRAFT, RETIRED, 99]) expect(getActiveBomEditState({ status, in_production: false }, all)).toBe('none')
  })
})
