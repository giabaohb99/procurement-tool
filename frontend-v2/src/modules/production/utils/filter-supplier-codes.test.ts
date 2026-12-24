import { describe, expect, it } from 'vitest'

import type { ProductSupplierCode } from '../types/product-supplier-code'
import { countOptions, filterSupplierCodes, getApproverValue, getUnitValue, NO_SUPPLIER_CODE_FILTER, NONE, type SupplierCodeTabFilterValues } from './filter-supplier-codes'

const row = (id: number, patch: Partial<ProductSupplierCode>) =>
  ({ id, supplier_id: 3, supplier_code: 'NCC', supplier_name: 'Cty A', supplier_item_code: '', supplier_item_name: '', supplier_unit_id: 5, supplier_unit_name: 'thùng',
    stock_condition: 1, status: 1, is_default: false, approved_by: null, approved_by_name: '', updated_at: '2026-12-14T02:00:00', ...patch }) as ProductSupplierCode
//  18:00 giờ UTC ngày 14 đã là 01:00 ngày 15 ở Việt Nam.
const rows = [row(1, {}), row(2, { status: 2, approved_by: 9, approved_by_name: 'Lan', is_default: true, updated_at: '2026-12-14T18:00:00' }), row(3, { supplier_id: 4, supplier_unit_id: null, supplier_unit_name: '', stock_condition: 2 })]
const ids = (patch: Partial<SupplierCodeTabFilterValues>, keyword = '') => filterSupplierCodes(rows, keyword, { ...NO_SUPPLIER_CODE_FILTER, ...patch })?.map((r) => r.id)

describe('filterSupplierCodes', () => {
  it('combines every filter with the search box', () => {
    expect(ids({})).toEqual([1, 2, 3])
    expect(ids({ status: '1' })).toEqual([1, 3])
    expect(ids({ status: '1', condition: '2' })).toEqual([3])
    expect(ids({ supplier: '3', isDefault: 'false' })).toEqual([1])
    expect(ids({ status: '2' }, 'cty b')).toEqual([])
    expect(filterSupplierCodes(undefined, '')).toBeUndefined()
  })

  it('finds pairs whose unit or approver is empty', () => {
    expect(ids({ unit: NONE })).toEqual([3])
    expect(ids({ approver: NONE })).toEqual([1, 3])
  })

  it('compares the day shown on screen, both ends included', () => {
    expect(ids({ from: '2026-12-15', to: '2026-12-15' })).toEqual([2])
    expect(ids({ to: '2026-12-14' })).toEqual([1, 3])
  })
})

describe('countOptions', () => {
  it('lists only values in use with their count, the empty one last', () => {
    expect(countOptions(rows, getUnitValue, (r) => r.supplier_unit_name || 'Chưa khai')).toEqual([{ value: '5', label: 'thùng (2)' }, { value: NONE, label: 'Chưa khai (1)' }])
    expect(countOptions(rows, getApproverValue, (r) => r.approved_by_name || 'Chưa ai duyệt').map((o) => o.label)).toEqual(['Lan (1)', 'Chưa ai duyệt (2)'])
  })
})
