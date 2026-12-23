import { describe, expect, it } from 'vitest'

import type { ProductHistoryChange } from '../types/product-history'
import { describeHistoryChange } from './history-change-text'

const change = (patch: Partial<ProductHistoryChange>): ProductHistoryChange => ({
  id: 1,
  at: '2026-12-12T14:05:00',
  table_name: 'tab_bom_line',
  row_id: 45,
  op: 2,
  op_label: 'Sửa',
  field: 'qty',
  before_value: '1.500000',
  after_value: '2',
  snapshot_json: null,
  is_masked: false,
  mask_reason: null,
  ...patch,
})

describe('describeHistoryChange', () => {
  it('formats a numeric field with formatDecimal and names the row and field', () => {
    const d = describeHistoryChange(change({}))
    expect(d.where).toBe('Dòng định mức #45')
    expect(d.field).toBe('Lượng cần')
    expect([d.before, d.after]).toEqual(['1,5', '2'])
    expect(d.maskNote).toBeNull()
  })

  it('does not run text fields through the number formatter (code stays intact)', () => {
    const d = describeHistoryChange(
      change({ table_name: 'tab_product_supplier_code', field: 'supplier_item_code', before_value: 'NH-001', after_value: '007' }),
    )
    expect([d.before, d.after]).toEqual(['NH-001', '007'])
  })

  it('maps code fields to the generated labels', () => {
    const d = describeHistoryChange(change({ field: 'line_role', before_value: '1', after_value: '3' }))
    expect([d.before, d.after]).toEqual(['Bao bì chứa', 'Nhãn'])
  })

  it('shows the raw column name when the field is not declared', () => {
    const d = describeHistoryChange(change({ field: 'unknown_col', before_value: 'a', after_value: 'b' }))
    expect(d.field).toBe('unknown_col')
    expect([d.before, d.after]).toEqual(['a', 'b'])
  })

  it('says no permission for a masked update and shows no values', () => {
    const d = describeHistoryChange(change({ is_masked: true, mask_reason: 'no_permission', before_value: null, after_value: null }))
    expect(d.maskNote).toBe('Không đủ quyền xem')
    expect(d.before).toBeNull()
  })

  it('says not stored for the pre-12/2026 rows', () => {
    const d = describeHistoryChange(change({ is_masked: true, mask_reason: 'not_stored', before_value: null, after_value: null }))
    expect(d.maskNote).toBe('Không lưu giá trị (ghi trước 12/2026)')
  })

  it('falls back to no permission when the mask reason is unknown or empty', () => {
    expect(describeHistoryChange(change({ is_masked: true, mask_reason: null })).maskNote).toBe('Không đủ quyền xem')
    expect(
      describeHistoryChange(change({ is_masked: true, mask_reason: 'weird' as never })).maskNote,
    ).toBe('Không đủ quyền xem')
  })

  it('turns "***" in a masked snapshot into "đã che" with the reason once', () => {
    const d = describeHistoryChange(
      change({
        op: 1,
        op_label: 'Thêm',
        field: null,
        before_value: null,
        after_value: null,
        is_masked: true,
        mask_reason: 'no_permission',
        snapshot_json: { id: 46, line_role: 3, component_text: '***', qty: '***' },
      }),
    )
    expect(d.pairs).toEqual([
      { label: 'Vai', value: 'Nhãn' },
      { label: 'Tên thành phần', value: 'đã che' },
      { label: 'Lượng cần', value: 'đã che' },
    ])
    expect(d.maskNote).toBe('Không đủ quyền xem')
    expect(JSON.stringify(d)).not.toContain('***')
  })

  it('keeps a literal "***" typed by a person when the row is not masked', () => {
    const d = describeHistoryChange(
      change({ op: 1, field: null, snapshot_json: { note: '***' } }),
    )
    expect(d.pairs).toEqual([{ label: 'Ghi chú', value: '***' }])
    expect(d.maskNote).toBeNull()
  })

  it('shows (trống) for null and empty snapshot values, not a dash', () => {
    const d = describeHistoryChange(change({ op: 3, op_label: 'Xóa', field: null, snapshot_json: { note: '', qty: null } }))
    expect(d.pairs.map((p) => p.value)).toEqual(['(trống)', '(trống)'])
  })

  it('shows (trống) for a null before value of an unmasked update', () => {
    const d = describeHistoryChange(change({ before_value: null }))
    expect(d.before).toBe('(trống)')
  })

  it('explains a masked add row that has no snapshot at all', () => {
    const d = describeHistoryChange(change({ op: 1, field: null, is_masked: true, mask_reason: 'not_stored', snapshot_json: null }))
    expect(d.maskNote).toBe('Không lưu giá trị (ghi trước 12/2026)')
  })
})
