import { describe, expect, it } from 'vitest'

import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { filterDestinationWarehouses, goesInTwoSteps, isSystemWarehouse, siteIdOf } from './destination-warehouse'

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
