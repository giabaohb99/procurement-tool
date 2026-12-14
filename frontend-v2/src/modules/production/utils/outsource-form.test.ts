import { describe, expect, it } from 'vitest'

import type { ProductionOrder, ProductionOrderLine } from '../types/production-order'
import { initialOutsourceFormState, validateOutsourceForm } from './outsource-form'

const line = (over: Partial<ProductionOrderLine> = {}) =>
  ({
    id: 11,
    product_code: 'TP01',
    product_name: 'Thành phẩm 01',
    unit: 'Chai',
    qty_needed: 102,
    qty_planned: 0,
    qty_sample: 2,
    remaining_to_plan: 102,
    ...over,
  }) as ProductionOrderLine
const order = { id: 5, company_id: 3, supplier_id: 8, supplier_name: 'NCC A', production_due: '2026-12-30' } as ProductionOrder

describe('initialOutsourceFormState — lập từ dòng đơn', () => {
  it('điền sẵn SL = phần còn lập lệnh, NCC + hạn của đơn, mẫu Lab vào lệnh đầu tiên', () => {
    const s = initialOutsourceFormState({ mode: 'line', order, line: line() })
    expect(s).toMatchObject({ productCode: 'TP01', supplierId: '8', companyId: '3', qty: 102, sample: 2, dueDate: '2026-12-30' })
  })

  it('dòng đã có lệnh thì lệnh sau mặc định mẫu 0 (mẫu đã nằm trong lệnh trước)', () => {
    expect(initialOutsourceFormState({ mode: 'line', order, line: line({ qty_planned: 50, remaining_to_plan: 52 }) }).sample).toBe(0)
  })

  it('phần còn lại nhỏ hơn số mẫu thì mẫu không vượt SL lệnh; phần còn âm (lệch số) về 0', () => {
    expect(initialOutsourceFormState({ mode: 'line', order, line: line({ remaining_to_plan: 1 }) }).sample).toBe(1)
    expect(initialOutsourceFormState({ mode: 'line', order, line: line({ remaining_to_plan: -4 }) }).qty).toBe(0)
  })

  it('đơn chưa chọn NCC (id 0) thì ô NCC trống chứ không phải "0"', () => {
    expect(initialOutsourceFormState({ mode: 'line', order: { ...order, supplier_id: 0 }, line: line() }).supplierId).toBe('')
  })
})

describe('validateOutsourceForm', () => {
  const ok = initialOutsourceFormState({ mode: 'line', order, line: line() })

  it('đủ thì không có câu chặn', () => expect(validateOutsourceForm({ mode: 'line', order, line: line() }, ok)).toBe(''))

  it('vượt phần còn lập lệnh thì chặn (máy chủ cũng 422)', () => {
    expect(validateOutsourceForm({ mode: 'line', order, line: line() }, { ...ok, qty: 103 })).toMatch(/chỉ còn 102/)
  })

  it('SL 0 hoặc âm, mẫu lớn hơn SL lệnh đều chặn', () => {
    const src = { mode: 'line' as const, order, line: line() }
    expect(validateOutsourceForm(src, { ...ok, qty: 0 })).not.toBe('')
    expect(validateOutsourceForm(src, { ...ok, qty: -1 })).not.toBe('')
    expect(validateOutsourceForm(src, { ...ok, qty: 5, sample: 6 })).not.toBe('')
  })

  it('lệnh Khác bắt thành phẩm, công ty và lý do ở Ghi chú (chỉ khoảng trắng không tính)', () => {
    const blank = initialOutsourceFormState({ mode: 'other' })
    const full = { ...blank, productCode: 'TP01', companyId: '3', supplierId: '8', qty: 10, note: 'Mẫu R&D' }
    expect(validateOutsourceForm({ mode: 'other' }, full)).toBe('')
    expect(validateOutsourceForm({ mode: 'other' }, { ...full, productCode: '' })).toMatch(/thành phẩm/)
    expect(validateOutsourceForm({ mode: 'other' }, { ...full, companyId: '' })).toMatch(/công ty/)
    expect(validateOutsourceForm({ mode: 'other' }, { ...full, note: '   ' })).toMatch(/lý do/)
  })

  it('sửa lệnh không bắt chọn lại NCC (NCC khóa khi sửa)', () => {
    const current = { id: 1, qty: 10, qty_sample: 0, supplier_id: 0, company_id: 3, kind: 1, priority: 2 } as never
    const s = { ...initialOutsourceFormState({ mode: 'edit', current }), qty: 10 }
    expect(validateOutsourceForm({ mode: 'edit', current }, s)).toBe('')
  })
})
