import { describe, expect, it } from 'vitest'

import { STOCK_CONDITION, WAREHOUSE_LEVEL_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import type { ReceiptRouteLine } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { emptyLine } from './stock-doc-form'
import {
  RECEIPT_CONDITION_OPTIONS,
  buildReceiptRouteRequest,
  failReceiptRoutes,
  isReceiptSite,
  mapReceiptRoutes,
  pickReceiptWarehouses,
  receiptConditionOptions,
  summarizeReceiptRoutes,
} from './receipt-route'

function wh(over: Partial<Warehouse>): Warehouse {
  return { id: 0, code: '', name: '', is_active: true, uses_stock_ledger: true, is_group: false, ...over }
}

const SITE = wh({ id: 10, code: 'DCT', name: 'Dego Cần Thơ', level: WAREHOUSE_LEVEL_CODE.SITE, is_group: true, uses_stock_ledger: false })
const NL = wh({ id: 11, code: 'DCT-NL', name: 'Nguyên liệu', level: WAREHOUSE_LEVEL_CODE.SUB, parent_id: 10, sub_kind: 1 })
const SCRAP = wh({ id: 12, code: 'DCT-HUY', name: 'Hủy', level: WAREHOUSE_LEVEL_CODE.SUB, parent_id: 10, sub_kind: 5 })
//  Kho vật lý chỉ còn kho con Hủy: không nhập vào được (máy không bao giờ xếp vào Hủy).
const SCRAP_ONLY_SITE = wh({ id: 20, code: 'AGR', name: 'Agri', level: WAREHOUSE_LEVEL_CODE.SITE, is_group: true })
const AGR_SCRAP = wh({ id: 21, code: 'AGR-HUY', name: 'Hủy', level: WAREHOUSE_LEVEL_CODE.SUB, parent_id: 20, sub_kind: 5 })
const TRANSIT = wh({ id: 30, code: 'DVC', name: 'Đang vận chuyển', level: WAREHOUSE_LEVEL_CODE.SITE, warehouse_type: WAREHOUSE_TYPE_CODE.TRANSIT })
const TRANSIT_SUB = wh({ id: 31, code: 'DVC-1', name: 'Xe 1', level: WAREHOUSE_LEVEL_CODE.SUB, parent_id: 30, sub_kind: 1 })
const LEGACY = wh({ id: 40, code: 'KHOCU', name: 'Kho cũ', level: WAREHOUSE_LEVEL_CODE.SUB, parent_id: null })
const LEGACY_OFF = wh({ id: 41, code: 'KHOTAT', name: 'Kho tắt sổ', level: WAREHOUSE_LEVEL_CODE.SUB, uses_stock_ledger: false })
const TOTAL = wh({ id: 1, code: 'TONG', name: 'Kho tổng', level: WAREHOUSE_LEVEL_CODE.TOTAL, is_group: true })
const STOPPED_SITE = wh({ id: 50, code: 'NGUNG', name: 'Ngưng', level: WAREHOUSE_LEVEL_CODE.SITE, is_active: false })
const STOPPED_SUB = wh({ id: 51, code: 'NGUNG-NL', name: 'NL', level: WAREHOUSE_LEVEL_CODE.SUB, parent_id: 50, sub_kind: 1 })

describe('pickReceiptWarehouses', () => {
  const all = [SITE, NL, SCRAP, SCRAP_ONLY_SITE, AGR_SCRAP, TRANSIT, TRANSIT_SUB, LEGACY, LEGACY_OFF, TOTAL, STOPPED_SITE, STOPPED_SUB]

  it('lists the site even though it carries the old group flag and no ledger flag, and never its subs', () => {
    const ids = pickReceiptWarehouses(all).map((w) => w.id)
    expect(ids).toContain(SITE.id)
    expect(ids).not.toContain(NL.id)
    expect(ids).not.toContain(SCRAP.id)
  })

  it('drops a site whose only sub is the scrap sub, the transit site, the total and a stopped site', () => {
    const ids = pickReceiptWarehouses(all).map((w) => w.id)
    for (const id of [SCRAP_ONLY_SITE.id, TRANSIT.id, TRANSIT_SUB.id, TOTAL.id, STOPPED_SITE.id, STOPPED_SUB.id]) {
      expect(ids).not.toContain(id)
    }
  })

  it('keeps a legacy ledger warehouse with no site above it, but not one without the ledger', () => {
    const ids = pickReceiptWarehouses(all).map((w) => w.id)
    expect(ids).toContain(LEGACY.id)
    expect(ids).not.toContain(LEGACY_OFF.id)
  })

  it('returns nothing for an empty catalogue', () => {
    expect(pickReceiptWarehouses([])).toEqual([])
  })
})

describe('isReceiptSite', () => {
  it('matches only level-1 warehouses that are not the transit site', () => {
    expect(isReceiptSite(SITE)).toBe(true)
    expect(isReceiptSite(TRANSIT)).toBe(false)
    expect(isReceiptSite(NL)).toBe(false)
    expect(isReceiptSite(undefined)).toBe(false)
    expect(isReceiptSite(null)).toBe(false)
  })
})

describe('receipt condition options', () => {
  it('offers the three conditions of the mockup in order, labels taken from the generated catalogue, no scrap', () => {
    expect(RECEIPT_CONDITION_OPTIONS.map((o) => o.value)).toEqual(['1', '4', '2'])
    for (const option of RECEIPT_CONDITION_OPTIONS) {
      expect(STOCK_CONDITION.find((o) => o.value === option.value)?.label).toBe(option.label)
    }
  })

  it('keeps an old Thu hồi line pickable so the select does not show blank', () => {
    expect(receiptConditionOptions(3).map((o) => o.value)).toEqual(['1', '4', '2', '3'])
    expect(receiptConditionOptions(1)).toBe(RECEIPT_CONDITION_OPTIONS)
    expect(receiptConditionOptions(99)).toBe(RECEIPT_CONDITION_OPTIONS)
  })
})

function route(index: number, over: Partial<ReceiptRouteLine> = {}): ReceiptRouteLine {
  return {
    index,
    product_id: 1,
    warehouse_id: 11,
    warehouse_code: 'DCT-NL',
    warehouse_name: 'Nguyên liệu',
    sub_kind: 1,
    uses_stock_ledger: true,
    error: '',
    ...over,
  }
}

describe('receipt-route request and result', () => {
  const lines = [
    emptyLine({ key: 'a', product_id: 7, condition: 2 }),
    emptyLine({ key: 'blank' }),
    emptyLine({ key: 'b', product_id: 8, condition: 0, owner_type: 0 }),
  ]

  it('sends only lines with a product, in order, with normal condition and own goods when empty', () => {
    expect(buildReceiptRouteRequest(lines)).toEqual({
      keys: ['a', 'b'],
      lines: [
        { product_id: 7, condition: 2, owner_type: 1 },
        { product_id: 8, condition: 1, owner_type: 1 },
      ],
    })
    expect(buildReceiptRouteRequest([])).toEqual({ keys: [], lines: [] })
  })

  it('maps results back by index, skipping indexes the request did not have', () => {
    const map = mapReceiptRoutes(['a', 'b'], [route(1, { warehouse_name: 'Bao bì' }), route(5)])
    expect(map.get('b')?.warehouse_name).toBe('Bao bì')
    expect(map.has('a')).toBe(false)
    expect(map.size).toBe(1)
    expect(mapReceiptRoutes(['a'], undefined).size).toBe(0)
  })

  it('marks every sent line with the server failure, falling back to a plain sentence when the message is blank', () => {
    const map = failReceiptRoutes(['a', 'b'], 'Kho nhận không thuộc kho bạn được giao')
    expect([...map.keys()]).toEqual(['a', 'b'])
    expect(map.get('b')).toMatchObject({ warehouse_id: null, sub_kind: null, error: 'Kho nhận không thuộc kho bạn được giao' })
    expect(failReceiptRoutes(['a'], '   ').get('a')?.error).toBe('Máy chưa xếp được kho con, thử lại sau')
    expect(failReceiptRoutes([], 'x').size).toBe(0)
    //  Lỗi cả lượt được dòng gom đếm là dòng chưa xếp được, không phải dòng đang chờ.
    const lines = [emptyLine({ key: 'a', product_id: 1 })]
    expect(summarizeReceiptRoutes(lines, failReceiptRoutes(['a'], 'x'))).toMatchObject({ errors: 1, pending: 0, groups: [] })
  })

  it('groups lines per sub, counts errors and pending lines, ignores lines without product', () => {
    const many = [
      emptyLine({ key: 'a', product_id: 1 }),
      emptyLine({ key: 'b', product_id: 2 }),
      emptyLine({ key: 'c', product_id: 3 }),
      emptyLine({ key: 'd', product_id: 4 }),
      emptyLine({ key: 'e', product_id: 5 }),
      emptyLine({ key: 'f' }),
    ]
    const routes = new Map([
      ['a', route(0)],
      ['b', route(1, { warehouse_id: 12, warehouse_name: 'Bao bì' })],
      ['c', route(2)],
      ['d', route(3, { warehouse_id: null, error: 'Kho Dego Cần Thơ chưa có kho con Lỗi' })],
    ])
    const summary = summarizeReceiptRoutes(many, routes)
    expect(summary.groups).toEqual([
      { warehouseId: 11, name: 'Nguyên liệu', subKind: 1, count: 2 },
      { warehouseId: 12, name: 'Bao bì', subKind: 1, count: 1 },
    ])
    expect(summary.errors).toBe(1)
    expect(summary.pending).toBe(1)
  })
})
