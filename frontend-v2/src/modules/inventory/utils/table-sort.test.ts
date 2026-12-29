import { describe, expect, it } from 'vitest'

import { sortParam, sortRows } from './table-sort'

describe('sortParam', () => {
  it('ghi dấu trừ khi giảm, vắng khi không xếp hoặc tên cột lạ', () => {
    expect(sortParam({ sortBy: 'date', sortDir: 'asc' }, ['date'])).toBe('date')
    expect(sortParam({ sortBy: 'date', sortDir: 'desc' }, ['date'])).toBe('-date')
    expect(sortParam({ sortBy: '', sortDir: 'asc' }, ['date'])).toBeUndefined()
    expect(sortParam({ sortBy: 'balance_qty', sortDir: 'asc' }, ['date'])).toBeUndefined()
  })
})

describe('sortRows', () => {
  const rows = [{ n: 2, t: 'Ngăn 10' }, { n: null, t: '' }, { n: -1, t: 'Ngăn 2' }, { n: 2, t: 'Ấ' }]
  it('ô trống nằm cuối ở cả hai chiều, số bằng nhau giữ thứ tự cũ', () => {
    expect(sortRows(rows, 'asc', (r) => r.n).map((r) => r.t)).toEqual(['Ngăn 2', 'Ngăn 10', 'Ấ', ''])
    expect(sortRows(rows, 'desc', (r) => r.n).map((r) => r.t)).toEqual(['Ngăn 10', 'Ấ', 'Ngăn 2', ''])
  })
  it('xếp chữ theo tiếng Việt, số trong chữ theo giá trị', () => {
    expect(sortRows(rows, 'asc', (r) => r.t).map((r) => r.t)).toEqual(['Ấ', 'Ngăn 2', 'Ngăn 10', ''])
  })
  it('không chọn cột thì giữ nguyên', () => {
    expect(sortRows(rows, 'asc', undefined)).toBe(rows)
  })
})
