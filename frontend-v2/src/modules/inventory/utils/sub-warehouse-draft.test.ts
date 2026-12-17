import { describe, expect, it } from 'vitest'

import { WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import {
  buildTemplateDrafts,
  createSubDraft,
  describeLockedBucket,
  diffSubWarehouses,
  isDraftOn,
  toggleBucketDraft,
  toSiteSubPayloads,
  toSubDraft,
  validateSubDrafts,
} from './sub-warehouse-draft'
import { DEGO_CT, makeSub, SLIM_CT } from './warehouse-site-fixture'

const original = SLIM_CT.subs
const drafts = () => original.map(toSubDraft)

describe('separate bins of a new site (screen 4, mockup 16/12 frame 3)', () => {
  it('switches on the bins of each site type and never lists the usable bin the server makes itself', () => {
    const kinds = (type: number) => buildTemplateDrafts(type).map((d) => [d.name, d.sub_kind])
    expect(kinds(WAREHOUSE_TYPE_CODE.COMPANY)).toEqual([
      ['Lỗi', SUB_KIND.DEFECT],
      ['Chờ hủy', SUB_KIND.SCRAP],
    ])
    expect(kinds(WAREHOUSE_TYPE_CODE.PROCESSOR)).toEqual([
      ['Lỗi', SUB_KIND.DEFECT],
      ['Chờ hủy', SUB_KIND.SCRAP],
      ['Giữ hộ', SUB_KIND.HELD],
    ])
    expect(kinds(WAREHOUSE_TYPE_CODE.TRADING)).toEqual([
      ['Hàng khách trả lỗi', SUB_KIND.DEFECT],
      ['Chờ hủy', SUB_KIND.SCRAP],
    ])
    for (const type of [WAREHOUSE_TYPE_CODE.COMPANY, WAREHOUSE_TYPE_CODE.PROCESSOR, WAREHOUSE_TYPE_CODE.TRADING]) {
      expect(buildTemplateDrafts(type).some((d) => d.sub_kind === SUB_KIND.USABLE || d.sub_kind === SUB_KIND.PENDING_QC)).toBe(false)
    }
  })

  it('gives no bins for a type without a template instead of guessing', () => {
    expect(buildTemplateDrafts(WAREHOUSE_TYPE_CODE.TRANSIT)).toEqual([])
    expect(buildTemplateDrafts(0)).toEqual([])
  })

  it('sends only switched-on bins, empty codes for the server to suggest, no item groups', () => {
    const [defect, scrap] = buildTemplateDrafts(WAREHOUSE_TYPE_CODE.TRADING)
    const payload = toSiteSubPayloads([{ ...defect, name: '  Hàng trả  ' }, { ...scrap, removed: true }])
    expect(payload).toEqual([{ code: '', name: 'Hàng trả', sub_kind: SUB_KIND.DEFECT, sort_order: 1, item_group_ids: [] }])
  })

  it('sends an empty list when every bin is off, leaving the usable bin to the server', () => {
    const off = buildTemplateDrafts(WAREHOUSE_TYPE_CODE.COMPANY).map((d) => ({ ...d, removed: true }))
    expect(toSiteSubPayloads(off)).toEqual([])
  })
})

describe('toggleBucketDraft', () => {
  it('adds a new bin named after its kind when the site never had one', () => {
    const next = toggleBucketDraft(drafts(), SUB_KIND.HELD, true)
    const added = next.find((d) => d.sub_kind === SUB_KIND.HELD)
    expect(added).toMatchObject({ id: null, name: 'Giữ hộ', code: '', is_active: true, removed: false })
    expect(next).toHaveLength(original.length + 1)
  })

  it('turns an old switched-off bin back on instead of making a second one', () => {
    const start = drafts().map((d) => (d.id === 43 ? { ...d, is_active: false } : d))
    const next = toggleBucketDraft(start, SUB_KIND.SCRAP, true)
    expect(next).toHaveLength(start.length)
    expect(next.find((d) => d.id === 43)?.is_active).toBe(true)
  })

  it('switches a saved empty bin off as inactive, never as a delete', () => {
    const next = toggleBucketDraft(drafts(), SUB_KIND.SCRAP, false)
    expect(next.find((d) => d.id === 43)).toMatchObject({ is_active: false, removed: false })
  })

  it('refuses to switch off a bin that still holds goods, even if the switch is clicked', () => {
    //  Ngăn Lỗi còn 6 mã: công tắc mờ, nhưng hàm vẫn tự gác (máy chủ cũng chặn, báo lỗi sau khi đã gửi nửa chừng).
    const next = toggleBucketDraft(drafts(), SUB_KIND.DEFECT, false)
    expect(next.find((d) => d.id === 42)?.is_active).toBe(true)
  })

  it('treats a bin without item_count but flagged with stock as holding goods', () => {
    const legacy = [toSubDraft(makeSub({ id: 1, code: 'L', name: 'Lỗi', sub_kind: 3, has_stock: true }))]
    expect(toggleBucketDraft(legacy, SUB_KIND.DEFECT, false)[0].is_active).toBe(true)
  })

  it('drops a new bin switched off before saving and brings the same one back when switched on again', () => {
    const withNew = toggleBucketDraft(drafts(), SUB_KIND.HELD, true)
    const off = toggleBucketDraft(withNew, SUB_KIND.HELD, false)
    const fresh = off.find((d) => d.sub_kind === SUB_KIND.HELD)
    expect(fresh?.removed).toBe(true)
    const back = toggleBucketDraft(off, SUB_KIND.HELD, true)
    expect(back.filter((d) => d.sub_kind === SUB_KIND.HELD)).toHaveLength(1)
    expect(back.find((d) => d.sub_kind === SUB_KIND.HELD)?.key).toBe(fresh?.key)
  })

  it('with a target key changes only that bin when an old site has two bins of one kind', () => {
    const two = [
      toSubDraft(makeSub({ id: 1, code: 'L1', name: 'Lỗi 1', sub_kind: 3, item_count: 0 })),
      toSubDraft(makeSub({ id: 2, code: 'L2', name: 'Lỗi 2', sub_kind: 3, item_count: 0 })),
    ]
    const next = toggleBucketDraft(two, SUB_KIND.DEFECT, false, 'sub-2')
    expect(next.map(isDraftOn)).toEqual([true, false])
  })

  it('never touches the usable bin or an old pending bin when switching separate bins', () => {
    const legacy = DEGO_CT.subs.map(toSubDraft)
    const next = toggleBucketDraft(legacy, SUB_KIND.SCRAP, false)
    for (const draft of next.filter((d) => d.sub_kind !== SUB_KIND.SCRAP)) {
      expect(draft).toEqual(legacy.find((d) => d.key === draft.key))
    }
  })
})

describe('diffSubWarehouses', () => {
  it('sends nothing when nothing changed', () => {
    expect(diffSubWarehouses(original, drafts())).toEqual([])
  })

  it('sends only name and active flag for saved bins, never code, kind, order or accounting code', () => {
    const next = drafts().map((d) =>
      d.id === 42 ? { ...d, name: ' Hàng hỏng ', code: 'KHAC', sub_kind: SUB_KIND.SCRAP } : d.id === 43 ? { ...d, is_active: false } : d,
    )
    expect(diffSubWarehouses(original, next)).toEqual([
      { type: 'update', key: 'sub-42', id: 42, payload: { name: 'Hàng hỏng' } },
      { type: 'update', key: 'sub-43', id: 43, payload: { is_active: false } },
    ])
  })

  it('creates a newly switched-on bin after every old column and skips one switched off again', () => {
    const added = createSubDraft(SUB_KIND.HELD)
    const dropped = { ...createSubDraft(SUB_KIND.DEFECT), removed: true }
    expect(diffSubWarehouses(original, [...drafts(), added, dropped])).toEqual([
      {
        type: 'create',
        key: added.key,
        payload: { code: '', name: 'Giữ hộ', sub_kind: SUB_KIND.HELD, sort_order: 4, misa_code: '', alias: '', item_group_ids: [] },
      },
    ])
  })

  it('numbers new bins after the highest saved order even when the saved orders have gaps', () => {
    const gappy = original.map((sub, index) => ({ ...sub, sort_order: [2, 9, 5][index] }))
    const ops = diffSubWarehouses(gappy, [...gappy.map(toSubDraft), createSubDraft(SUB_KIND.HELD)])
    expect(ops).toHaveLength(1)
    expect(ops[0].type === 'create' && ops[0].payload.sort_order).toBe(10)
  })

  it('creates on a site with no saved bin starting from order 1', () => {
    const ops = diffSubWarehouses([], [createSubDraft(SUB_KIND.DEFECT)])
    expect(ops[0].type === 'create' && ops[0].payload.sort_order).toBe(1)
  })
})

describe('validateSubDrafts', () => {
  it('accepts the saved list as is', () => {
    expect(validateSubDrafts(drafts())).toEqual([])
  })

  it('requires a name on bins that are on, and names the bin by its kind', () => {
    const next = drafts().map((d) => (d.id === 42 ? { ...d, name: '   ' } : d))
    expect(validateSubDrafts(next)).toEqual(['Ngăn Lỗi: chưa có tên.'])
  })

  it('ignores an empty name on a bin that is off', () => {
    const next = drafts().map((d) => (d.id === 43 ? { ...d, name: '', is_active: false } : d))
    expect(validateSubDrafts([...next, { ...createSubDraft(SUB_KIND.HELD, ''), removed: true }])).toEqual([])
  })
})

describe('describeLockedBucket', () => {
  it('tells the item count and the bin name, as in the mockup', () => {
    expect(describeLockedBucket(toSubDraft(original[1]))).toBe('Còn 6 mã ở ngăn Lỗi, chuyển hết ra trước khi tắt')
  })

  it('falls back to the kind label and to the word goods when the server gives no count', () => {
    const legacy = toSubDraft(makeSub({ id: 1, code: 'X', name: ' ', sub_kind: 5, has_stock: true }))
    expect(describeLockedBucket(legacy)).toBe('Còn hàng ở ngăn Chờ hủy, chuyển hết ra trước khi tắt')
  })

  it('keeps the item count of a saved bin for the editor to show', () => {
    expect(toSubDraft(original[0]).item_count).toBe(412)
  })
})
