import { describe, expect, it } from 'vitest'

import type { LotMatchItem } from '../types/stock-lot'
import { cleanLotNo, judgeLot, sameLotNo } from './lot-match'

const lot = (id: number, supplierId: number | null, lot_no = 'L-0512'): LotMatchItem => ({
  id,
  lot_no,
  supplier: supplierId ? { id: supplierId, name: `Nhà ${supplierId}` } : null,
  exp_date: null,
})

describe('số lô giống nhau', () => {
  it('bỏ khoảng trắng thừa và hoa thường, giữ dấu gạch', () => {
    expect(cleanLotNo('  L  0512 ')).toBe('L 0512')
    expect(sameLotNo('l-0512 ', 'L-0512')).toBe(true)
    expect(sameLotNo('L0512', 'L-0512')).toBe(false)
  })
})

describe('judgeLot (plan 261229 mục 9 điểm 3)', () => {
  it('phiếu có nhà cung cấp: gắn lô của đúng nơi đó dù nơi khác cũng có', () => {
    expect(judgeLot({ exact: [lot(1, 9), lot(2, 7)], similar: [] }, 7, false)).toEqual({ kind: 'attach', lot: lot(2, 7) })
  })
  it('phiếu có nhà cung cấp: chỉ có lô nơi khác hoặc chưa ghi nơi làm ra thì hỏi, cho tạo mới', () => {
    expect(judgeLot({ exact: [lot(1, 9)], similar: [] }, 7, false)).toEqual({ kind: 'ask', lots: [lot(1, 9)], canCreate: true })
    expect(judgeLot({ exact: [lot(3, null)], similar: [] }, 7, false)).toMatchObject({ kind: 'ask' })
  })
  it('phiếu không có nhà cung cấp: một lô thì gắn, hai lô thì hỏi và không có nút tạo mới', () => {
    expect(judgeLot({ exact: [lot(1, 9)], similar: [] }, null, false)).toMatchObject({ kind: 'attach' })
    expect(judgeLot({ exact: [lot(1, 9), lot(2, 7)], similar: [] }, null, false)).toMatchObject({ kind: 'ask', canCreate: false })
  })
  it('chưa có lô nào: lô mới, kèm lô gần giống; đã bấm tạo mới thì không hỏi nữa', () => {
    expect(judgeLot({ exact: [], similar: [lot(4, 7)] }, 7, false)).toEqual({ kind: 'new', similar: [lot(4, 7)] })
    expect(judgeLot({ exact: [lot(1, 9)], similar: [] }, 7, true)).toEqual({ kind: 'new', similar: [] })
  })
})
