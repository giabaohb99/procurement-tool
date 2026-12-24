import { describe, expect, it } from 'vitest'

import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { getBomActions, getBomEditActions, isBomScopeLocked } from './bom-actions'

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
  it('active: revise (bom.create) and the separate note/valid-to edit (bom.write), never line edit or delete', () => {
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
  it('replacement boms lock the scope fields', () => {
    expect(isBomScopeLocked({ replaces_bom_id: 4 })).toBe(true)
    expect(isBomScopeLocked({ replaces_bom_id: null })).toBe(false)
  })
})
