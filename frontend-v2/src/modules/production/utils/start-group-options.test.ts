import { describe, expect, it } from 'vitest'

import type { Attribute, AttributeUsage } from '../types/attribute'
import { getStartGroups } from './start-group-options'

const attribute = (id: number, name: string): Attribute => ({
  id, code: `a${id}`, name, data_type: 1, data_type_label: 'Chữ', unit_id: null, unit_name: '', is_system: false, sort_order: id, is_active: true, options: [],
})
const attributes = [attribute(1, 'Chất liệu'), attribute(2, 'Màu sắc')]
const groups = [
  { id: 12, name: 'Nắp' }, { id: 1, name: 'Nhãn' }, { id: 3, name: 'Nhãn Thùng' }, { id: 33, name: 'Chai Pet' }, { id: 8, name: 'NL Nhập khẩu' },
]
const usage: AttributeUsage[] = [
  { attribute_id: 1, product_count: 0, groups, top_options: [] },
  { attribute_id: 2, product_count: 0, groups: [{ id: 1, name: 'Nhãn' }], top_options: [] },
  { attribute_id: 99, product_count: 0, groups: [{ id: 50, name: 'Của ô đã ngưng' }], top_options: [] },
]
const names = (role: string, product = '') => getStartGroups(usage, attributes, role, product).map((g) => g.name)

describe('getStartGroups', () => {
  it('lists each group once with its attributes, skipping attributes no longer offered', () => {
    expect(getStartGroups(usage, attributes, '1', '')[0]).toEqual({ id: 1, name: 'Nhãn', attributeNames: ['Chất liệu', 'Màu sắc'] })
    expect(names('1')).toEqual(['Nhãn', 'Nắp', 'Chai Pet', 'Nhãn Thùng'])
  })

  it('puts the closest name first, ignoring accents, and never matches inside a word', () => {
    expect(names('1', 'NHAN THUNG 20 chai')).toEqual(['Nhãn Thùng', 'Nhãn', 'Chai Pet', 'Nắp'])
    expect(names('1', 'Napkin')).toEqual(names('1'))
  })

  it('follows the item role: materials only get material groups, finished goods get none', () => {
    expect(names('2')).toEqual(['NL Nhập khẩu'])
    expect(names('4', 'Chai Pet')).toEqual([])
  })
})
