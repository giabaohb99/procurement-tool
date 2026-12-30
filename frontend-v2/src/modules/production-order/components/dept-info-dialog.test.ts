import { describe, expect, it } from 'vitest'

import type { DeptInfo } from '../types/production-order'
import { countEmptyCells } from './dept-info-dialog'

const info = {
  has_ready_dates: true,
  fields: [
    { field_key: 'formula', label: 'Công thức', data_type: 1, options: null },
    { field_key: 'note', label: 'Ghi chú', data_type: 1, options: null },
  ],
} as unknown as DeptInfo

describe('countEmptyCells (plan điều 40)', () => {
  it('đếm trạng thái chưa chọn, hai ngày đủ và ô theo định nghĩa; khoảng trắng coi như trống', () => {
    expect(
      countEmptyCells(info, [
        { order_line_id: 1, state: 0, ready_date_internal: null, ready_date_tax: '2027-01-05', values: { formula: '  ' } },
        { order_line_id: 2, state: 1, ready_date_internal: '2027-01-05', ready_date_tax: '2027-01-05', values: { formula: 'CT', note: 'x' } },
      ]),
    ).toBe(4)
    expect(countEmptyCells({ ...info, has_ready_dates: false, fields: [] }, [
      { order_line_id: 1, state: 2, ready_date_internal: null, ready_date_tax: null, values: {} },
    ])).toBe(0)
  })
})
