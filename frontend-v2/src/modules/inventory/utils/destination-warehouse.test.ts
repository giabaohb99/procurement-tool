import { describe, expect, it } from 'vitest'

import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import {
  filterDestinationWarehouses,
  filterKeeperWarehouses,
  goesInTwoSteps,
  isSystemWarehouse,
  pickDestinationWarehouses,
  siteIdOf,
} from './destination-warehouse'

//  Hai kho vật lý thường DEGOCT (10), AGRI (20), kho Đang vận chuyển (90), Kho cảng (95) và một kho cũ chưa xếp cấp (7).
const warehouses = [
  { id: 10, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.COMPANY },
  { id: 11, level: 2, parent_id: 10, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 12, level: 2, parent_id: 10, sub_kind: SUB_WAREHOUSE_KIND_CODE.DEFECT },
  { id: 13, level: 2, parent_id: 10, sub_kind: SUB_WAREHOUSE_KIND_CODE.SCRAP },
  { id: 14, level: 2, parent_id: 10, sub_kind: SUB_WAREHOUSE_KIND_CODE.HELD },
  { id: 20, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.COMPANY },
  { id: 21, level: 2, parent_id: 20, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 90, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.TRANSIT },
  { id: 91, level: 2, parent_id: 90, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 95, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.PORT },
  { id: 96, level: 2, parent_id: 95, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 7, level: 2, parent_id: null, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
]

describe('filterDestinationWarehouses', () => {
  it('drops Hủy, Giữ hộ and every system warehouse with its subs, keeps Lỗi (phase-02 mục 3.1)', () => {
    expect(filterDestinationWarehouses(warehouses).map((w) => w.id)).toEqual([10, 11, 12, 20, 21, 7])
  })

  it('treats a sub as system even when only its parent carries the system type', () => {
    const byId = new Map(warehouses.map((w) => [w.id, w]))
    expect(isSystemWarehouse(warehouses[8], byId)).toBe(true)
    expect(isSystemWarehouse(warehouses[1], byId)).toBe(false)
  })
})

describe('goesInTwoSteps', () => {
  it('says two steps between subs of two ordinary sites', () => {
    expect(goesInTwoSteps(11, 21, warehouses)).toBe(true)
    expect(goesInTwoSteps(11, 20, warehouses)).toBe(true)
  })

  it('stays one step inside a site, from the port, or into the old hand-picked transit sub', () => {
    expect(goesInTwoSteps(11, 12, warehouses)).toBe(false)
    expect(goesInTwoSteps(96, 21, warehouses)).toBe(false)
    expect(goesInTwoSteps(11, 91, warehouses)).toBe(false)
  })

  it('says nothing when a side is missing, unknown, or an old warehouse with no site', () => {
    expect(goesInTwoSteps(null, 21, warehouses)).toBe(false)
    expect(goesInTwoSteps(11, undefined, warehouses)).toBe(false)
    expect(goesInTwoSteps(11, 999, warehouses)).toBe(false)
    expect(goesInTwoSteps(7, 21, warehouses)).toBe(false)
    expect(siteIdOf(warehouses[11])).toBeNull()
  })
})

describe('filterKeeperWarehouses (L11)', () => {
  const list = [{ id: 10 }, { id: 11 }, { id: 21 }]

  it('keeps everything when the server says no filter or has not answered', () => {
    expect(filterKeeperWarehouses(list, null)).toEqual(list)
    expect(filterKeeperWarehouses(list, undefined)).toEqual(list)
  })

  it('keeps only the keeper warehouses and ignores ids not in the list', () => {
    expect(filterKeeperWarehouses(list, [11, 999]).map((w) => w.id)).toEqual([11])
  })

  //  [] là thủ kho chưa được giao kho: ô rỗng, không được hiểu nhầm thành không lọc.
  it('returns nothing for a keeper with no warehouse yet', () => {
    expect(filterKeeperWarehouses(list, [])).toEqual([])
  })

  it('does not hand back the caller list itself', () => {
    expect(filterKeeperWarehouses(list, null)).not.toBe(list)
  })
})

describe('pickDestinationWarehouses (phần A)', () => {
  //  Thêm cờ dùng được / sổ kho cho bộ kho ở đầu tệp.
  const full = warehouses.map((w) => ({ ...w, is_active: true, is_group: false, uses_stock_ledger: w.level === 2 }))

  it('offers other physical sites and receivable subs, not the source site, system warehouses, Hủy or Giữ hộ', () => {
    const ids = pickDestinationWarehouses(full, 11).map((w) => w.id)
    expect(ids).toContain(20)
    expect(ids).toContain(21)
    expect(ids).toContain(12)
    expect(ids).not.toContain(10)
    expect(ids).not.toContain(13)
    expect(ids).not.toContain(14)
    expect(ids).not.toContain(90)
    expect(ids).not.toContain(95)
  })

  //  Lỗi 15/12: kho con của Đang vận chuyển lọt vào ô khi danh sách truyền vào chỉ có kho con (kho cha bị lọc trước).
  it('drops transit and port subs even though their parents are not receivable', () => {
    const ids = pickDestinationWarehouses(full, 11).map((w) => w.id)
    expect(ids).not.toContain(91)
    expect(ids).not.toContain(96)
  })

  it('lists every normal site while the source is not picked yet', () => {
    const ids = pickDestinationWarehouses(full, null).map((w) => w.id)
    expect(ids).toContain(10)
    expect(ids).toContain(20)
  })

  it('skips inactive sites and subs without the stock ledger', () => {
    const rows = full.map((w) => (w.id === 20 ? { ...w, is_active: false } : w.id === 21 ? { ...w, uses_stock_ledger: false } : w))
    const ids = pickDestinationWarehouses(rows, 11).map((w) => w.id)
    expect(ids).not.toContain(20)
    expect(ids).not.toContain(21)
  })

  //  Bấm thử 15/12: Kho giao là Bao bì mà ô Kho đến vẫn liệt kê Bao bì (chuyển vào chính nó).
  it('never offers the source sub itself, only its sibling subs', () => {
    const ids = pickDestinationWarehouses(full, 11).map((w) => w.id)
    expect(ids).not.toContain(11)
    expect(ids).toContain(12)
  })
})
