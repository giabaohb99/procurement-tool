import { describe, expect, it } from 'vitest'

import type { BomExplodeLine } from '../types/bom'
import { bomStatusTone, explodeRoleLabels, getExplodeRowId, supplierLabel } from './bom-explode-rows'

const line = (patch: Partial<BomExplodeLine> = {}): BomExplodeLine => ({
  level: 1,
  parent_product_code: 'X',
  component_code: 'A',
  component_text: '',
  line_roles: [9],
  qty: '1',
  unit_name: 'kg',
  supplied_by: 1,
  effective_supplied_by: 1,
  child_bom_id: null,
  is_stock_item: true,
  warnings: [],
  ...patch,
})

describe('getExplodeRowId', () => {
  it('hai dòng cùng mã ở hai mã cha có khóa khác nhau', () => {
    expect(getExplodeRowId(line({ parent_product_code: 'X' }), 0)).not.toBe(
      getExplodeRowId(line({ parent_product_code: 'Y' }), 1),
    )
  })
  it('dòng không mã dùng chữ tự do, hai dòng chữ khác nhau không đụng', () => {
    const a = getExplodeRowId(line({ component_code: '', component_text: 'Keo' }), 0)
    const b = getExplodeRowId(line({ component_code: '', component_text: 'Băng dính' }), 1)
    expect(a).toContain('Keo')
    expect(a).not.toBe(b)
  })
  it('cùng mọi thứ chỉ khác chỉ số vẫn khác khóa', () => {
    expect(getExplodeRowId(line(), 0)).not.toBe(getExplodeRowId(line(), 1))
  })
})

describe('nhãn', () => {
  it('nhiều vai nối bằng dấu phẩy', () => expect(explodeRoleLabels([9, 10])).toBe('Nguyên liệu, Phụ gia'))
  it('vai lạ không làm ô trống', () => expect(explodeRoleLabels([77])).toBe('Vai 77'))
  it('bên lo theo bộ mã', () => {
    expect(supplierLabel(1)).toBe('Bên mình')
    expect(supplierLabel(3)).toBe('Nơi gia công')
  })
  it('tông trạng thái', () => {
    expect(bomStatusTone(1)).toBe('neutral')
    expect(bomStatusTone(2)).toBe('pending')
    expect(bomStatusTone(3)).toBe('done')
    expect(bomStatusTone(4)).toBe('danger')
  })
})
