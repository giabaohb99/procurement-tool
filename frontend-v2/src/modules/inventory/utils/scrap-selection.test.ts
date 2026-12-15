import { describe, expect, it } from 'vitest'

import type { SubStockRow } from '../types/warehouse-site'
import {
  canScrapFromSub,
  computeScrapLineValue,
  findScrapSubs,
  getScrapRowBlock,
  isScrapMismatch,
  sumScrapLines,
  toggleScrapPage,
  toggleScrapPick,
  type ScrapPick,
} from './scrap-selection'
import { DEGO_CT, makeSub, PENDING_ROW, PORT, TRANSIT } from './warehouse-site-fixture'

const ROW: SubStockRow = { ...PENDING_ROW, condition: 1, company_id: 4, qty: 100, avg_cost: 1200, value: 120000 }

describe('scrap selection rules (phase-02 11.2)', () => {
  it('refuses scrap, held and system sub warehouses as a source', () => {
    expect(canScrapFromSub(DEGO_CT, { sub_kind: 1 })).toBe(true)
    expect(canScrapFromSub(DEGO_CT, { sub_kind: 3 })).toBe(true)
    expect(canScrapFromSub(DEGO_CT, { sub_kind: 5 })).toBe(false)
    expect(canScrapFromSub(DEGO_CT, { sub_kind: 4 })).toBe(false)
    expect(canScrapFromSub(PORT, { sub_kind: 1 })).toBe(false)
    expect(canScrapFromSub(TRANSIT, { sub_kind: 0 })).toBe(false)
  })

  it('blocks held lines, zero or negative stock, and lines without a company', () => {
    expect(getScrapRowBlock(ROW)).toBeNull()
    expect(getScrapRowBlock({ ...ROW, owner_type: 3 })).toMatch(/giữ hộ/)
    expect(getScrapRowBlock({ ...ROW, qty: 0 })).toBe('Tồn bằng 0')
    expect(getScrapRowBlock({ ...ROW, qty: -5 })).toBe('Tồn bằng 0')
    expect(getScrapRowBlock({ ...ROW, company_id: null })).not.toBeNull()
    expect(getScrapRowBlock({ ...ROW, company_id: 0 })).not.toBeNull()
  })

  it('marks a line of another sub warehouse or another company as a mismatch only after a first pick', () => {
    const picks: ScrapPick[] = [{ key: 'a', subId: 12, companyId: 4, row: ROW }]
    expect(isScrapMismatch([], 99, 99)).toBe(false)
    expect(isScrapMismatch(picks, 12, 4)).toBe(false)
    expect(isScrapMismatch(picks, 13, 4)).toBe(true)
    expect(isScrapMismatch(picks, 12, 5)).toBe(true)
  })

  it('never adds a blocked or mismatched line, but always lets a picked line go', () => {
    const first = toggleScrapPick([], ROW, 12)
    expect(first).toHaveLength(1)
    expect(toggleScrapPick(first, { ...ROW, product_id: 9, company_id: 5 }, 12)).toHaveLength(1)
    expect(toggleScrapPick(first, { ...ROW, product_id: 9 }, 13)).toHaveLength(1)
    expect(toggleScrapPick(first, { ...ROW, product_id: 9, qty: 0 }, 12)).toHaveLength(1)
    expect(toggleScrapPick(first, ROW, 12)).toHaveLength(0)
  })

  it('page toggle picks the company of the first pickable line, then clears the page', () => {
    const rows = [
      { ...ROW, product_id: 1, owner_type: 2 },
      { ...ROW, product_id: 2, company_id: 5 },
      { ...ROW, product_id: 3 },
    ]
    const picked = toggleScrapPage([], rows, 12)
    expect(picked.map((pick) => pick.row.product_id)).toEqual([2])
    expect(toggleScrapPage(picked, rows, 12)).toEqual([])
  })

  it('takes the first active scrap sub in column order', () => {
    const site = {
      subs: [
        makeSub({ id: 40, code: 'H2', name: 'Hủy 2', sub_kind: 5, sort_order: 9 }),
        makeSub({ id: 41, code: 'H0', name: 'Hủy cũ', sub_kind: 5, sort_order: 1, is_active: false }),
        makeSub({ id: 42, code: 'H1', name: 'Hủy 1', sub_kind: 5, sort_order: 2 }),
      ],
    }
    expect(findScrapSubs(site).map((sub) => sub.id)).toEqual([42, 40])
    expect(findScrapSubs({ subs: [] })).toEqual([])
  })

  it('values a line from the average cost, or prorates the line value when no average cost came', () => {
    expect(computeScrapLineValue({ key: 'a', row: ROW, qty: 35 })).toBe(42000)
    expect(computeScrapLineValue({ key: 'a', row: { ...ROW, avg_cost: null }, qty: 25 })).toBe(30000)
    expect(computeScrapLineValue({ key: 'a', row: { ...ROW, avg_cost: null, value: null }, qty: 25 })).toBeNull()
  })

  it('sums only positive quantities and keeps value null when no line has one', () => {
    const total = sumScrapLines([
      { key: 'a', row: ROW, qty: 10 },
      { key: 'b', row: { ...ROW, avg_cost: null, value: null }, qty: -3 },
    ])
    expect(total).toEqual({ qty: 10, unit: 'Cái', value: 12000 })
    expect(sumScrapLines([{ key: 'b', row: { ...ROW, avg_cost: null, value: null }, qty: 4 }]).value).toBeNull()
    expect(sumScrapLines([]).qty).toBe(0)
  })
})
