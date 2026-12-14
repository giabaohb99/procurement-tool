import { describe, expect, it } from 'vitest'

import { WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import {
  buildTemplateDrafts,
  createSubDraft,
  diffSubWarehouses,
  moveDraft,
  suggestSubCode,
  toSiteSubPayloads,
  toSubDraft,
  validateSubDrafts,
} from './sub-warehouse-draft'
import { DEGO_CT } from './warehouse-site-fixture'

const original = DEGO_CT.subs
const drafts = () => original.map(toSubDraft)

describe('suggested sub warehouse code', () => {
  it('appends the kind suffix and a number when taken', () => {
    expect(suggestSubCode('degoct', 2, [])).toBe('DEGOCTQ')
    expect(suggestSubCode('DEGOCT', 2, ['degoctq'])).toBe('DEGOCTQ2')
    expect(suggestSubCode('DEGOCT', 4, [])).toBe('DEGOCTG')
  })

  it('leaves usable sub warehouses and empty site codes to the user', () => {
    expect(suggestSubCode('DEGOCT', 1, [])).toBe('')
    expect(suggestSubCode('  ', 2, [])).toBe('')
  })
})

describe('moveDraft', () => {
  it('swaps neighbours and ignores moves past either edge', () => {
    expect(moveDraft(['a', 'b', 'c'], 1, -1)).toEqual(['b', 'a', 'c'])
    expect(moveDraft(['a', 'b', 'c'], 0, -1)).toEqual(['a', 'b', 'c'])
    expect(moveDraft(['a', 'b', 'c'], 2, 1)).toEqual(['a', 'b', 'c'])
    expect(moveDraft([], 0, 1)).toEqual([])
  })
})

describe('diffSubWarehouses', () => {
  it('sends nothing when nothing changed', () => {
    expect(diffSubWarehouses(original, drafts())).toEqual([])
  })

  it('never sends a code or kind change for a sub warehouse that already has documents', () => {
    const next = drafts().map((d) => (d.code === 'NLDEGO' ? { ...d, code: 'NLMOI', sub_kind: 3 } : d))
    expect(diffSubWarehouses(original, next)).toEqual([])
  })

  it('sends code and kind for a sub warehouse without documents', () => {
    const next = drafts().map((d) => (d.code === 'TPDEGO' ? { ...d, code: 'TPMOI', sub_kind: 2 } : d))
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', key: 'sub-13', id: 13, payload: { code: 'TPMOI', sub_kind: 2 } }])
  })

  it('replaces the whole item group set, sorted and without duplicates, only when it changed', () => {
    const same = drafts().map((d) => (d.id === 12 ? { ...d, item_group_ids: [7, 7] } : d))
    expect(diffSubWarehouses(original, same)).toEqual([])
    const next = drafts().map((d) => (d.id === 12 ? { ...d, item_group_ids: [9, 7, 9] } : d))
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', key: 'sub-12', id: 12, payload: { item_group_ids: [7, 9] } }])
    const cleared = drafts().map((d) => (d.id === 12 ? { ...d, item_group_ids: [] } : d))
    expect(diffSubWarehouses(original, cleared)).toEqual([{ type: 'update', key: 'sub-12', id: 12, payload: { item_group_ids: [] } }])
  })

  it('deletes first, skips documented ones, and renumbers the order without removed rows', () => {
    const next = drafts().map((d) => (d.id === 11 || d.id === 13 ? { ...d, removed: true } : d))
    const ops = diffSubWarehouses(original, next)
    //  11 có phiếu: không xóa; 13 chưa có phiếu: xóa, đứng đầu danh sách việc.
    expect(ops[0]).toEqual({ type: 'delete', key: 'sub-13', id: 13 })
    expect(ops.some((op) => op.type === 'delete' && op.id === 11)).toBe(false)
  })

  it('creates new rows without is_active and drops new rows removed before saving', () => {
    const added = { ...createSubDraft(3), name: 'Lỗi 2', code: 'degoctl2' }
    const dropped = { ...createSubDraft(1), name: 'Bỏ', removed: true }
    const ops = diffSubWarehouses(original, [...drafts(), added, dropped])
    expect(ops).toEqual([
      {
        type: 'create',
        key: added.key,
        payload: {
          code: 'DEGOCTL2',
          name: 'Lỗi 2',
          sub_kind: 3,
          sort_order: 7,
          misa_code: '',
          alias: '',
          item_group_ids: [],
        },
      },
    ])
  })

  it('normalises the alias list and keeps old codes untouched', () => {
    const next = drafts().map((d) => (d.id === 13 ? { ...d, alias: ' a , ,b ' } : d))
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', key: 'sub-13', id: 13, payload: { alias: 'a,b' } }])
  })

  it('sends is_active only for saved rows that were switched off', () => {
    const next = drafts().map((d) => (d.id === 15 ? { ...d, is_active: false } : d))
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', key: 'sub-15', id: 15, payload: { is_active: false } }])
  })
})

describe('validateSubDrafts', () => {
  it('accepts the saved list as is', () => {
    expect(validateSubDrafts(drafts())).toEqual([])
  })

  it('lets a new row leave the code empty for the server to suggest', () => {
    expect(validateSubDrafts([...drafts(), { ...createSubDraft(1), name: 'Kho mới' }])).toEqual([])
  })

  it('requires a name, a code on saved rows, a plain code on new rows, and no duplicates', () => {
    const rows = [
      { ...drafts()[0], name: ' ' },
      { ...drafts()[1], code: '' },
      { ...createSubDraft(1), name: 'Mới', code: 'có dấu' },
      { ...createSubDraft(1), name: 'Trùng', code: 'nldego' },
    ]
    const errors = validateSubDrafts(rows)
    expect(errors[0]).toBe('Dòng 1: chưa có tên cột.')
    expect(errors[1]).toBe('Dòng 2: chưa có mã kho con.')
    expect(errors[2]).toMatch(/^Dòng 3: /)
    expect(errors[3]).toBe('Dòng 4: mã NLDEGO bị trùng.')
  })

  it('ignores removed rows, so their code can be reused', () => {
    const rows = [{ ...drafts()[0], removed: true }, { ...createSubDraft(1), name: 'Mới', code: 'NLDEGO' }]
    expect(validateSubDrafts(rows)).toEqual([])
  })
})

describe('sub warehouse table of a new site (screen 4)', () => {
  it('fills the template of each site type, new rows with empty codes for the server to suggest', () => {
    const factory = buildTemplateDrafts(WAREHOUSE_TYPE_CODE.COMPANY)
    expect(factory.map((d) => [d.name, d.sub_kind])).toEqual([
      ['Nguyên liệu', 1],
      ['Bao bì', 1],
      ['Bán thành phẩm', 1],
      ['Thành phẩm', 1],
      ['Chờ kiểm', 2],
      ['Lỗi', 3],
      ['Hủy', 5],
    ])
    expect(factory.every((d) => d.id === null && d.code === '' && d.is_active)).toBe(true)
    expect(new Set(factory.map((d) => d.key)).size).toBe(factory.length)
    expect(buildTemplateDrafts(WAREHOUSE_TYPE_CODE.PROCESSOR).map((d) => d.name)).toEqual(['Hàng DEGO', 'Lỗi', 'Hủy', 'Giữ hộ'])
  })

  it('gives an empty table for a type with no template instead of guessing', () => {
    expect(buildTemplateDrafts(WAREHOUSE_TYPE_CODE.TRANSIT)).toEqual([])
    expect(buildTemplateDrafts(0)).toEqual([])
  })

  it('sends SiteSubIn only: table order from 1, removed rows dropped, no accounting code, alias or active flag', () => {
    const [first, second, third] = buildTemplateDrafts(WAREHOUSE_TYPE_CODE.TRADING)
    const payload = toSiteSubPayloads([
      { ...second, code: ' ctl ', item_group_ids: [9, 2, 9] },
      { ...first, removed: true },
      { ...third, misa_code: 'KT', alias: 'X' },
    ])
    expect(payload).toEqual([
      { code: 'CTL', name: 'Hàng khách trả lỗi', sub_kind: 3, sort_order: 1, item_group_ids: [2, 9] },
      { code: '', name: 'Hủy', sub_kind: 5, sort_order: 2, item_group_ids: [] },
    ])
  })

  it('keeps the item count of a saved sub for the editor to show', () => {
    expect(toSubDraft(original[0]).item_count).toBe(40)
  })
})
