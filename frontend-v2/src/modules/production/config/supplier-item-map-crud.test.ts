import { describe, expect, it } from 'vitest'

import { SUPPLIER_ITEM_MAP_STATUS_CODE as S } from '@/shared/constants/statuses'
import type { SupplierItemMap } from '../types/supplier-item-map'
import { splitConfirmableMaps } from './supplier-item-map-crud'

function row(id: number, over: Partial<SupplierItemMap> = {}): SupplierItemMap {
  return {
    id,
    supplier_code: 'Hà Long',
    supplier_item_code: `M${id}`,
    supplier_item_name: '',
    product_code: 'CPT0114',
    qty_per_unit: 1,
    item_kind: 0,
    status: S.DRAFT,
    confirmed_by: 0,
    note: '',
    created_by: 0,
    updated_by: 0,
    product_exists: true,
    ...over,
  }
}

describe('splitConfirmableMaps', () => {
  it('chỉ giữ dòng chưa chốt, có mã DEGO và không do người đang chốt nhập', () => {
    const rows = [
      row(1),
      row(2, { status: S.CONFIRMED }),
      row(3, { status: S.INACTIVE }),
      row(4, { product_exists: false }),
      row(5, { created_by: 7 }),
      row(6, { updated_by: 7 }),
      row(7, { created_by: 9 }),
    ]
    const { ok, mine, blocked } = splitConfirmableMaps(rows, 7)
    expect(ok.map((r) => r.id)).toEqual([1, 7])
    expect(mine).toBe(2)
    expect(blocked).toBe(3)
  })

  it('dòng nạp bằng script (người nhập = 0) ai chốt cũng được', () => {
    expect(splitConfirmableMaps([row(1)], 0).ok).toHaveLength(1)
  })
})
