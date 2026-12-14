import { describe, expect, it } from 'vitest'

import type { ProductAttributeField } from '../types/item-master'
import { EXTRA_SECTION_TITLE, groupAttributeSections } from './attribute-sections'

function field(id: number, section = '', isExtra = false): ProductAttributeField {
  return {
    attribute_id: id,
    code: `a${id}`,
    name: `A${id}`,
    data_type: 1,
    unit_label: '',
    is_required: false,
    is_identity: false,
    sort_order: id,
    is_active: true,
    options: [],
    is_extra: isExtra,
    section,
    value: null,
    value_text: '',
  }
}

const ids = (fields: ProductAttributeField[]) => fields.map((f) => f.attribute_id)

describe('groupAttributeSections', () => {
  it('không ô nào có nhóm thì trả một nhóm không tên gồm cả thuộc tính riêng', () => {
    const out = groupAttributeSections([field(1), field(2)], [field(9, '', true)])
    expect(out).toHaveLength(1)
    expect(out[0].title).toBe('')
    expect(ids(out[0].fields)).toEqual([1, 2, 9])
  })

  it('không có ô nào thì trả mảng rỗng', () => {
    expect(groupAttributeSections([], [])).toEqual([])
  })

  it('giữ thứ tự nhóm theo ô đầu tiên, ô không nhóm lên đầu, thuộc tính riêng xuống cuối', () => {
    const out = groupAttributeSections(
      [
        field(1, 'Định danh'),
        field(2, 'Pháp lý'),
        field(3),
        field(4, 'Định danh'),
        field(5, ' Pháp lý '),
      ],
      [field(9, '', true)],
    )
    expect(out.map((s) => s.title)).toEqual(['', 'Định danh', 'Pháp lý', EXTRA_SECTION_TITLE])
    expect(ids(out[1].fields)).toEqual([1, 4])
    expect(ids(out[2].fields)).toEqual([2, 5])
    expect(ids(out[3].fields)).toEqual([9])
  })

  it('có nhóm mà không có thuộc tính riêng thì không dựng nhóm Thuộc tính riêng', () => {
    const out = groupAttributeSections([field(1, 'Định danh')], [])
    expect(out.map((s) => s.title)).toEqual(['Định danh'])
  })
})
