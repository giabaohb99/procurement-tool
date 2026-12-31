import { describe, expect, it } from 'vitest'

import { makeable, suggestSources, type Source } from './material-sources'

const at = (site: string, brand: string, qty: number, code = 'N'): Source => ({ code, site, brand, qty })

describe('vật tư lấy từ đâu', () => {
  it('đúng thương hiệu trước, kho nhiều hàng trước, thiếu mới lấy thương hiệu khác', () => {
    const { takes, missing } = suggestSources(100, [at('B', 'X', 500), at('A', 'DEGO', 30), at('C', 'DEGO', 50)], 'DEGO')
    expect(takes.map((row) => [row.site, row.take, row.own])).toEqual([['C', 50, true], ['A', 30, true], ['B', 20, false]])
    expect(missing).toBe(0)
  })
  it('hàng dùng chung tính như đúng thương hiệu; vẫn thiếu thì báo số thiếu', () => {
    const { takes, missing } = suggestSources(100, [at('A', '', 60)], 'DEGO')
    expect(takes[0]).toMatchObject({ take: 60, own: true })
    expect(missing).toBe(40)
  })
  it('số làm được theo thương hiệu là vật tư hết trước nhất', () => {
    const stock: Record<string, Source[]> = { CHAI: [at('A', 'DEGO', 1000)], NAP: [at('A', '', 505)] }
    const lines = [{ code: 'CHAI', name: 'Chai', per: 1 }, { code: 'NAP', name: 'Nắp', per: 1.01 }]
    expect(makeable(lines, (code) => stock[code], 'DEGO')).toEqual({ qty: 500, limit: 'Nắp' })
    expect(makeable(lines, (code) => stock[code], 'X')).toEqual({ qty: 0, limit: 'Chai' })
  })
})
