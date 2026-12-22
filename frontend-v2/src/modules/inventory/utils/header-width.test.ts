import { describe, expect, it } from 'vitest'

import { estimateHeaderWidth } from './header-width'

describe('estimateHeaderWidth', () => {
  //  Bề rộng chữ thật đo trên dev 22/12/2026; ước phải đủ chỗ cho chữ mà không phình quá.
  it.each([
    ['Tổng sổ sách (gồm Chờ hủy)', 174],
    ['Xuất cho sản xuất (giá trị)', 158],
    ['Đặt theo lượng tối thiểu', 149],
    ['Số lượng (+ vào, − ra)', 135],
    ['Còn bao nhiêu ngày', 122],
    ['Nhập mua (SL)', 91],
    ['Lô dùng được', 85],
    ['ĐMH đang về', 84],
    ['Kho F49 - Icare', 91],
  ])('leaves room for %s', (label, measured) => {
    const text = estimateHeaderWidth(label, true) - 44
    expect(text).toBeGreaterThanOrEqual(measured)
    expect(text).toBeLessThanOrEqual(measured + 35)
    expect(estimateHeaderWidth(label, false)).toBe(estimateHeaderWidth(label, true) - 20)
  })
})
