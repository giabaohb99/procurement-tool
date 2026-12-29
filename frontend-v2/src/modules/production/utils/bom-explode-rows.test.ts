import { describe, expect, it } from 'vitest'

import { bomStatusTone, explodeRoleLabels, supplierLabel } from './bom-explode-rows'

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
