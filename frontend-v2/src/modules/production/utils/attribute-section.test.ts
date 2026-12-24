import { describe, expect, it } from 'vitest'

import { groupBySection, moveId, splitIntoBalancedColumns } from './attribute-section'

const size = { id: 3, name: 'Kích thước', sort_order: 2 }
const look = { id: 7, name: 'Đặc điểm', sort_order: 1 }

describe('groupBySection', () => {
  it('follows the section order, keeps the item order, and puts ungrouped items last', () => {
    const items = [{ n: 'x' }, { n: 'dài', s: size }, { n: 'màu', s: look }, { n: 'cao', s: size }]
    expect(groupBySection(items, (i) => i.s).map((c) => [c.title, c.items.map((i) => i.n)])).toEqual([
      ['Đặc điểm', ['màu']], ['Kích thước', ['dài', 'cao']], ['Khác', ['x']],
    ])
  })
  it('does not call everything "Khác" when nothing is grouped', () => {
    expect(groupBySection([{ s: null }], (i) => i.s)[0].title).toBe('Thông tin')
    expect(groupBySection([], () => null)).toEqual([])
  })
})

describe('moveId', () => {
  it('moves one step and stays put at both ends or for an unknown id', () => {
    expect(moveId([1, 2, 3], 2, -1)).toEqual([2, 1, 3])
    expect(moveId([1, 2, 3], 2, 1)).toEqual([1, 3, 2])
    expect(moveId([1, 2, 3], 1, -1)).toEqual([1, 2, 3])
    expect(moveId([1, 2, 3], 3, 1)).toEqual([1, 2, 3])
    expect(moveId([1, 2, 3], 9, 1)).toEqual([1, 2, 3])
  })
})

describe('splitIntoBalancedColumns', () => {
  const split = (rows: number[], count?: number) => splitIntoBalancedColumns(rows, (r) => r, count)

  it('puts each card in the shorter column so both ends stay close', () => {
    expect(split([1, 3, 2])).toEqual([[1, 2], [3]])
    expect(split([1, 3, 5, 1])).toEqual([[1, 5], [3, 1]])
  })

  it('gives three cards a column each on a wide screen and puts the fourth under the shortest', () => {
    expect(split([1, 3, 2], 3)).toEqual([[1], [3], [2]])
    expect(split([1, 3, 2, 1], 3)).toEqual([[1, 1], [3], [2]])
    expect(split([1, 3], 3)).toEqual([[1], [3]])
  })

  it('leaves no empty column', () => {
    expect(split([4])).toEqual([[4]])
    expect(split([])).toEqual([])
  })
})
