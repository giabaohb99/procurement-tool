import { describe, expect, it } from 'vitest'

import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { getBomActions, getBomEditActions, isBomScopeLocked } from './bom-actions'

const all = () => true
const none = () => false
const only = (...keys: string[]) => (entity: string, action: string) => keys.includes(`${entity}.${action}`)
const bom = (status: number, is_default = false) => ({ status, is_default })

describe('getBomActions', () => {
  it('changing the status is only for bom.approve', () => {
    expect(getBomActions(bom(BOM_STATUS_CODE.DRAFT), only('bom.approve', 'bom.write'))).toEqual(['activate'])
    for (const status of Object.values(BOM_STATUS_CODE)) expect(getBomActions(bom(status), only('bom.read', 'bom.write', 'bom.create', 'bom.delete'))).toEqual([])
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
  it('pending: content is locked for everyone, copying is still fine', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.PENDING), all)).toEqual(['duplicate'])
  })
  it('active: only a revision, even with every permission', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.ACTIVE), all)).toEqual(['revise', 'duplicate'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.ACTIVE), only('bom.write', 'bom.delete', 'bom.approve'))).toEqual([])
  })
  it('retired: only the note edit with bom.write; unknown statuses have no edit action', () => {
    expect(getBomEditActions(s(BOM_STATUS_CODE.RETIRED), all)).toEqual(['editMeta', 'duplicate'])
    expect(getBomEditActions(s(BOM_STATUS_CODE.RETIRED), only('bom.read'))).toEqual([])
    expect(getBomEditActions(s(0), all)).toEqual([])
    expect(getBomEditActions(s(99), none)).toEqual([])
  })
  it('duplicate: every known status, only with bom.create', () => {
    for (const status of Object.values(BOM_STATUS_CODE)) {
      expect(getBomEditActions(s(status), only('bom.create'))).toContain('duplicate')
      expect(getBomEditActions(s(status), only('bom.read', 'bom.write', 'bom.delete', 'bom.approve'))).not.toContain('duplicate')
    }
  })
  it('a replacement locks the scope fields', () => {
    expect(isBomScopeLocked({ replaces_bom_id: 4 })).toBe(true)
    expect(isBomScopeLocked({ replaces_bom_id: null })).toBe(false)
  })
})

describe('a bom with a hidden part (duoc-CR-933)', () => {
  it('cannot be activated, revised, duplicated or deleted', () => {
    const hidden = (status: number) => ({ status, is_default: false, content_hidden: true })
    expect(getBomActions(hidden(BOM_STATUS_CODE.DRAFT), all)).toEqual(['export'])
    expect(getBomActions(hidden(BOM_STATUS_CODE.ACTIVE), all)).toEqual(['setDefault', 'retire', 'export'])
    expect(getBomEditActions(hidden(BOM_STATUS_CODE.ACTIVE), all)).toEqual([])
    expect(getBomEditActions(hidden(BOM_STATUS_CODE.DRAFT), all)).toEqual(['edit'])
  })
  it('has no edit button when the server says the base type is not editable here', () => {
    expect(getBomEditActions({ status: BOM_STATUS_CODE.DRAFT, editable_types: ['bom_formula'] }, only('bom.write'))).toEqual([])
    expect(getBomEditActions({ status: BOM_STATUS_CODE.DRAFT, editable_types: ['bom'] }, only('bom.write'))).toEqual(['edit'])
  })
})
