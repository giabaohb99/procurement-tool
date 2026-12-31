import { describe, expect, it } from 'vitest'

import type { DeptInfo } from '../types/production-order'
import { countEmptyCells, deptCells, emptyDraft, fillRows, resultLabel } from './dept-info'

const COMMON = [
  { value: 2, label: 'Duyệt' },
  { value: 3, label: 'Hủy' },
]
const info = {
  has_ready_dates: true,
  locked: false,
  state_options: [{ value: 1, label: 'Đủ tồn' }],
  fields: [
    { field_key: 'formula', label: 'Công thức', data_type: 1, options: null },
    { field_key: 'note', label: 'Ghi chú', data_type: 1, options: null },
  ],
} as unknown as DeptInfo
const row = (patch: object) => ({ order_line_id: 1, state: 0, ready_date_internal: null, ready_date_tax: null, values: {}, ...patch })

describe('countEmptyCells (plan điều 40, 69)', () => {
  it('đếm tình trạng tồn chưa chọn, hai ngày đủ và ô theo định nghĩa; khoảng trắng coi như trống', () => {
    expect(
      countEmptyCells(info, [
        row({ ready_date_tax: '2027-01-05', values: { formula: '  ' } }),
        row({ state: 1, ready_date_internal: '2027-01-05', ready_date_tax: '2027-01-05', values: { formula: 'CT', note: 'x' } }),
      ]),
    ).toBe(4)
  })

  it('bộ kết quả chung để trống thì không đếm, vì máy ghi Duyệt', () => {
    expect(countEmptyCells({ ...info, state_options: COMMON, has_ready_dates: false, fields: [] }, [row({})])).toBe(0)
  })
})

describe('resultLabel (plan điều 69)', () => {
  const common = { ...info, state_options: COMMON }
  it('chưa duyệt đơn mà đã ghi thì là Ghi trước, không phải Duyệt', () => {
    expect(resultLabel(common, 2)).toEqual({ text: 'Ghi trước: Duyệt', done: false })
    expect(resultLabel(common, 0)).toEqual({ text: 'Chưa ghi', done: false })
  })
  it('đã duyệt đơn: dòng để trống coi là Duyệt; riêng tình trạng tồn thì vẫn là chưa ghi', () => {
    expect(resultLabel({ ...common, locked: true }, 0)).toEqual({ text: 'Duyệt', done: true })
    expect(resultLabel({ ...common, locked: true }, 3)).toEqual({ text: 'Hủy', done: true })
    expect(resultLabel({ ...info, locked: true }, 0)).toEqual({ text: 'Chưa ghi', done: false })
  })
})

describe('nhóm ô theo máy chủ (plan điều 66)', () => {
  it('thứ tự ô theo nhóm; ô nhóm khác không lẫn vào', () => {
    const grouped = {
      ...info,
      fields: [
        { field_key: 'note', label: 'Ghi chú', data_type: 1, options: null, group_code: 'NOTE' },
        { field_key: 'formula', label: 'Công thức', data_type: 1, options: null, group_code: 'SEMI' },
      ],
      groups: [
        { code: 'SEMI', name: 'Bán thành phẩm', layout: 'fields' },
        { code: 'NOTE', name: 'Ghi chú', layout: 'fields' },
      ],
    } as unknown as DeptInfo
    expect(deptCells(grouped, row({})).map((cell) => cell.label)).toEqual(['Công thức', 'Ghi chú'])
  })

  it('nhập nhanh: chỉ điền dòng được chọn, ô để trống giữ nguyên phần đã ghi, không đụng số mẫu', () => {
    const rows = [
      { ...row({ values: { formula: 'CŨ', note: 'riêng' } }), qty_sample: 5 },
      { ...row({ order_line_id: 2, state: 1, values: { formula: 'B' } }), qty_sample: 9 },
      row({ order_line_id: 3 }),
    ]
    const [first, second, third] = fillRows(rows, { ...emptyDraft(), state: 2, values: { formula: 'CT', note: ' ' } }, new Set([1, 3]))
    expect(first).toMatchObject({ order_line_id: 1, state: 2, values: { formula: 'CT', note: 'riêng' }, qty_sample: 5 })
    expect(second).toBe(rows[1])
    expect(third).toMatchObject({ state: 2, values: { formula: 'CT' } })
  })
})
