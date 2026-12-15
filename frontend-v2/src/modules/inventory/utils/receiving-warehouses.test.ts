import { describe, expect, it } from 'vitest'

import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import type { ReceivingWarehouse } from '../types/receiving'
import { arrangeReceivingWarehouses } from './receiving-warehouses'

const mine = (id: number, name: string, parentName: string, isDefect = false): ReceivingWarehouse => ({
  id, code: `K${id}`, name, parent_name: parentName, is_defect: isDefect, uses_stock_ledger: true,
})

//  Bấm thử 15/12 (B9): ô liệt kê cả *Đang vận chuyển › Hàng đang đi đường*, Dego Cần Thơ nằm rải rác.
const LIST = [
  mine(31, 'Lỗi', 'Dego Cần Thơ', true),
  mine(91, 'Hàng đang đi đường', 'Đang vận chuyển'),
  mine(21, 'Nguyên liệu', 'Kho Lab Dego'),
  mine(32, 'Bao bì', 'Dego Cần Thơ'),
  mine(35, 'Hủy', 'Dego Cần Thơ'),
  mine(1, 'Kho tổng', ''),
  mine(33, 'Thành phẩm', 'Dego Cần Thơ'),
  mine(96, 'Hàng về cảng', 'Kho cảng'),
]
const CATALOGUE = [
  { id: 1, level: 0, is_group: true, warehouse_type: WAREHOUSE_TYPE_CODE.COMPANY },
  { id: 90, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.TRANSIT },
  { id: 91, level: 2, parent_id: 90, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 30, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.COMPANY },
  { id: 31, level: 2, parent_id: 30, sub_kind: SUB_WAREHOUSE_KIND_CODE.DEFECT },
  { id: 32, level: 2, parent_id: 30, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 33, level: 2, parent_id: 30, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 35, level: 2, parent_id: 30, sub_kind: SUB_WAREHOUSE_KIND_CODE.SCRAP },
  { id: 20, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.COMPANY },
  { id: 21, level: 2, parent_id: 20, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 95, level: 1, warehouse_type: WAREHOUSE_TYPE_CODE.PORT },
  { id: 96, level: 2, parent_id: 95, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
]

describe('arrangeReceivingWarehouses', () => {
  //  A1 đính chính 15/12: hàng nhập khẩu theo ĐMH nhận ở *Kho cảng › Hàng về cảng*, nên Kho cảng phải ở lại.
  it('drops transit, Hủy and the group warehouse but keeps the port, grouped by site with the defect sub last', () => {
    expect(arrangeReceivingWarehouses(LIST, CATALOGUE).map((w) => w.id)).toEqual([32, 33, 31, 96, 21])
  })

  it('keeps every warehouse but still sorts when the catalogue is not readable', () => {
    const ids = arrangeReceivingWarehouses(LIST, undefined).map((w) => w.id)
    expect(ids).toHaveLength(LIST.length)
    //  Ba kho con của Dego Cần Thơ đứng liền nhau.
    const site = ids.map((id) => LIST.find((w) => w.id === id)?.parent_name)
    const first = site.indexOf('Dego Cần Thơ')
    expect(site.slice(first, first + 4)).toEqual(Array(4).fill('Dego Cần Thơ'))
  })

  it('keeps a warehouse the catalogue does not know (server still guards)', () => {
    expect(arrangeReceivingWarehouses([mine(77, 'Mới', 'AGRI')], CATALOGUE).map((w) => w.id)).toEqual([77])
  })

  it('does not mutate the list it is given', () => {
    const copy = [...LIST]
    arrangeReceivingWarehouses(LIST, CATALOGUE)
    expect(LIST).toEqual(copy)
  })

  it('returns nothing for an empty list', () => {
    expect(arrangeReceivingWarehouses([], CATALOGUE)).toEqual([])
  })
})
