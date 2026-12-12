import { describe, expect, it } from 'vitest'

import { SUB_KIND, SUB_KIND_ORDER, SUB_KIND_STYLE, subKindStyle } from './sub-warehouse-kind-style'

describe('sub-warehouse-kind-style', () => {
  it('khớp luật tính của plan mục 2.3: Giữ hộ và Hủy không tính vào kho tổng, chỉ Dùng được là dùng được', () => {
    const counted = SUB_KIND_ORDER.filter((k) => SUB_KIND_STYLE[k].countsInTotal)
    expect(counted).toEqual([SUB_KIND.USABLE, SUB_KIND.PENDING_QC, SUB_KIND.DEFECT])
    expect(SUB_KIND_ORDER.filter((k) => SUB_KIND_STYLE[k].usable)).toEqual([SUB_KIND.USABLE])
    expect(SUB_KIND_STYLE[SUB_KIND.HELD].hasValue).toBe(false)
    expect(SUB_KIND_STYLE[SUB_KIND.SCRAP].hasValue).toBe(true)
  })

  it('mỗi loại một màu riêng', () => {
    const classes = Object.values(SUB_KIND_STYLE).map((s) => s.badgeClass)
    expect(new Set(classes).size).toBe(classes.length)
  })

  it('đọc được số dạng chuỗi, số lạ và rỗng trả null', () => {
    expect(subKindStyle('3')?.label).toBe('Lỗi')
    expect(subKindStyle('system')?.label).toBe('Kho hệ thống')
    expect(subKindStyle(9)).toBeNull()
    expect(subKindStyle(0)).toBeNull()
    expect(subKindStyle(null)).toBeNull()
    expect(subKindStyle(undefined)).toBeNull()
  })
})
