import { describe, expect, it } from 'vitest'

import { buildBomListColumns } from './bom-list-columns'

/** Sáu khóa xếp máy chủ nhận (`bom/list_service.py::SORT_KEYS`). Cột bật `sortable` mà máy chủ không nhận khóa là lỗi "bấm không ăn" (luật xếp cột mục 8). */
const SERVER_SORT_KEYS = ['code', 'product_code', 'status', 'valid_from', 'version_no', 'updated_at']

describe('buildBomListColumns', () => {
  const columns = buildBomListColumns()

  it('chỉ cột có khóa xếp của máy chủ mới bật xếp, và đủ sáu khóa', () => {
    expect(columns.filter((c) => c.sortable).map((c) => c.key).sort()).toEqual([...SERVER_SORT_KEYS].sort())
  })

  it('khóa cột không trùng nhau và nhãn tiêu đề không dùng chữ lóng', () => {
    const keys = columns.map((c) => c.key)
    expect(new Set(keys).size).toBe(keys.length)
    const headers = columns.map((c) => c.header).join('|')
    expect(headers).not.toMatch(/Bung|Nơi làm|Nơi sản xuất|Chưa mã\b/)
  })
})
