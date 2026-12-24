import { describe, expect, it } from 'vitest'

import {
  addQuickPick,
  collectApply,
  EMPTY_PICK,
  fillSelected,
  pickManual,
  shownUnit,
  toggleRow,
  toggleRows,
} from './unit-pick-state'

/** Trạng thái chọn của màn Mã chưa có đơn vị (plan 261224 gợi ý đơn vị mục 3.5). */
describe('unit pick state', () => {
  it('ticking a one-unit row keeps its suggested unit, so Save knows it from any page', () => {
    const state = toggleRow(EMPTY_PICK, 1, 7)
    expect(collectApply(state)).toEqual({ items: [{ product_id: 1, unit_id: 7 }], missing: 0 })
    expect(collectApply(toggleRow(state, 1, 7))).toEqual({ items: [], missing: 0 })
  })

  it('counts ticked rows without a unit as missing and sends none of them', () => {
    const state = toggleRow(toggleRow(EMPTY_PICK, 1, 7), 2, null)
    expect(collectApply(state)).toEqual({ items: [{ product_id: 1, unit_id: 7 }], missing: 1 })
  })

  it('shows the suggestion until the user picks, then the pick', () => {
    expect(shownUnit(EMPTY_PICK, 1, 7)).toBe(7)
    expect(shownUnit(pickManual(EMPTY_PICK, 1, 9), 1, 7)).toBe(9)
    expect(shownUnit(pickManual(EMPTY_PICK, 1, null), 1, 7)).toBeNull()
  })

  it('a manual pick ticks the row; clearing it leaves the tick but no unit', () => {
    const picked = pickManual(EMPTY_PICK, 2, 9)
    expect(collectApply(picked)).toEqual({ items: [{ product_id: 2, unit_id: 9 }], missing: 0 })
    expect(collectApply(pickManual(picked, 2, null))).toEqual({ items: [], missing: 1 })
  })

  it('fills the ticked rows but never over a manual pick', () => {
    let state = toggleRow(EMPTY_PICK, 1, 7)
    state = toggleRow(state, 2, null)
    state = pickManual(state, 3, 9)
    const { state: filled, filled: count } = fillSelected(state, 5)
    expect(count).toBe(2)
    expect(collectApply(filled).items).toEqual([
      { product_id: 1, unit_id: 5 },
      { product_id: 2, unit_id: 5 },
      { product_id: 3, unit_id: 9 },
    ])
  })

  it('quick pick ticks every returned code with its unit, keeping manual picks', () => {
    const state = addQuickPick(pickManual(EMPTY_PICK, 3, 9), [
      { product_id: 3, unit_id: 7 },
      { product_id: 4, unit_id: 7 },
    ])
    expect(collectApply(state).items).toEqual([
      { product_id: 3, unit_id: 9 },
      { product_id: 4, unit_id: 7 },
    ])
  })

  it('toggles a whole page: ticks what is missing, unticks when all are on', () => {
    const rows = [
      { product_id: 1, suggested_unit_id: 7 },
      { product_id: 2, suggested_unit_id: null },
    ]
    const on = toggleRows(toggleRow(EMPTY_PICK, 1, 7), rows)
    expect([...on.selected]).toEqual([1, 2])
    expect(toggleRows(on, rows).selected.size).toBe(0)
    expect(toggleRows(EMPTY_PICK, []).selected.size).toBe(0)
  })

  it('never changes the state it was given', () => {
    const before = toggleRow(EMPTY_PICK, 1, 7)
    toggleRow(before, 2, 8)
    pickManual(before, 1, 9)
    fillSelected(before, 5)
    addQuickPick(before, [{ product_id: 3, unit_id: 7 }])
    expect([...before.selected]).toEqual([1])
    expect(before.chosen.get(1)).toBe(7)
    expect(before.manual.size).toBe(0)
  })
})
