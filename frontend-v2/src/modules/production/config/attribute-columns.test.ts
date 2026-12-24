import { describe, expect, it } from 'vitest'

import { sortAttributeRows, type AttributeRow } from './attribute-columns'
import { buildAttributeGroupRows } from './attribute-group-columns'

const row = (id: number, name: string, data_type: number, options = 0, product_count = 0) =>
  ({ id, name, data_type, data_type_label: '', unit_name: '', options: Array.from({ length: options }), product_count, groups: [] }) as unknown as AttributeRow
const rows = [row(1, 'Đục', 4, 3, 5), row(2, 'Dài', 2, 0, 9), row(3, 'Ấm', 4, 8, 5)]
const ids = (by: string, dir: 'asc' | 'desc') => sortAttributeRows(rows, by, dir).map((r) => r.id)

describe('sortAttributeRows', () => {
  it('sorts names the Vietnamese way and breaks ties by id', () => {
    expect(ids('name', 'asc')).toEqual([3, 2, 1])
    expect(ids('product_count', 'desc')).toEqual([2, 1, 3])
  })

  it('sorts by status, last change and section, keeping ungrouped last both ways', () => {
    const list = [
      { ...row(1, 'A', 4), is_active: false, updated_at: '2026-12-01T00:00:00' },
      { ...row(2, 'B', 4), is_active: true, updated_at: '2026-12-03T00:00:00', section: { id: 1, name: 'Kích thước', sort_order: 1 } },
      { ...row(3, 'C', 4), is_active: true, updated_at: '2026-12-02T00:00:00', section: { id: 2, name: 'Đặc điểm', sort_order: 2 } },
    ]
    const sorted = (by: string, dir: 'asc' | 'desc') => sortAttributeRows(list, by, dir).map((r) => r.id)
    expect(sorted('is_active', 'asc')).toEqual([2, 3, 1])
    expect(sorted('updated_at', 'desc')).toEqual([2, 3, 1])
    expect(sorted('section', 'asc')).toEqual([3, 2, 1])
    expect(sorted('section', 'desc')).toEqual([2, 3, 1])
  })

  it('leaves the dictionary order when nothing is chosen', () => {
    expect(ids('', 'asc')).toEqual([1, 2, 3])
  })
})

describe('buildAttributeGroupRows', () => {
  const chai = { id: 7, name: 'Chai' }
  const nap = { id: 8, name: 'Nắp' }
  const used = [{ ...rows[0]!, groups: [chai] }, { ...rows[1]!, groups: [chai, nap] }] as AttributeRow[]

  it('turns attribute -> groups into group -> attributes, groups without fields last', () => {
    const result = buildAttributeGroupRows(used, [{ id: 1, name: 'Bao' }, nap, chai], '')
    expect(result.map((r) => [r.name, r.attributes.map((a) => a.name)])).toEqual([['Chai', ['Đục', 'Dài']], ['Nắp', ['Dài']], ['Bao', []]])
  })

  it('still lists the assigned groups when the viewer cannot read the group catalogue', () => {
    expect(buildAttributeGroupRows(used, undefined, '').map((r) => r.name)).toEqual(['Chai', 'Nắp'])
  })

  it('finds a group by its own name or by an attribute inside it', () => {
    expect(buildAttributeGroupRows(used, [nap, chai], 'nap').map((r) => r.name)).toEqual(['Nắp'])
    expect(buildAttributeGroupRows(used, [nap, chai], 'duc').map((r) => r.name)).toEqual(['Chai'])
  })
})
