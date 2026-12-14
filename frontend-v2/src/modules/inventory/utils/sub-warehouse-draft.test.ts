import { describe, expect, it } from 'vitest'

import {
  createSubDraft,
  diffSubWarehouses,
  moveDraft,
  suggestSubCode,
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
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', id: 13, payload: { code: 'TPMOI', sub_kind: 2 } }])
  })

  it('replaces the whole item group set, sorted and without duplicates, only when it changed', () => {
    const same = drafts().map((d) => (d.id === 12 ? { ...d, item_group_ids: [7, 7] } : d))
    expect(diffSubWarehouses(original, same)).toEqual([])
    const next = drafts().map((d) => (d.id === 12 ? { ...d, item_group_ids: [9, 7, 9] } : d))
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', id: 12, payload: { item_group_ids: [7, 9] } }])
    const cleared = drafts().map((d) => (d.id === 12 ? { ...d, item_group_ids: [] } : d))
    expect(diffSubWarehouses(original, cleared)).toEqual([{ type: 'update', id: 12, payload: { item_group_ids: [] } }])
  })

  it('deletes first, skips documented ones, and renumbers the order without removed rows', () => {
    const next = drafts().map((d) => (d.id === 11 || d.id === 13 ? { ...d, removed: true } : d))
    const ops = diffSubWarehouses(original, next)
    //  11 có phiếu: không xóa; 13 chưa có phiếu: xóa, đứng đầu danh sách việc.
    expect(ops[0]).toEqual({ type: 'delete', id: 13 })
    expect(ops.some((op) => op.type === 'delete' && op.id === 11)).toBe(false)
  })

  it('creates new rows without is_active and drops new rows removed before saving', () => {
    const added = { ...createSubDraft(3), name: 'Lỗi 2', code: 'degoctl2' }
    const dropped = { ...createSubDraft(1), name: 'Bỏ', removed: true }
    const ops = diffSubWarehouses(original, [...drafts(), added, dropped])
    expect(ops).toEqual([
      {
        type: 'create',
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
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', id: 13, payload: { alias: 'a,b' } }])
  })

  it('sends is_active only for saved rows that were switched off', () => {
    const next = drafts().map((d) => (d.id === 15 ? { ...d, is_active: false } : d))
    expect(diffSubWarehouses(original, next)).toEqual([{ type: 'update', id: 15, payload: { is_active: false } }])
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
