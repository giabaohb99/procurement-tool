import { describe, expect, it } from 'vitest'

import { MAX_TRAIL_LENGTH, canPush, cutTrail, parseTrail, pushTrail, serializeTrail } from './where-used-trail'

describe('where-used-trail', () => {
  it('chỉ có mã gốc khi không có tham số', () => {
    expect(parseTrail(null, 5)).toEqual([5])
    expect(parseTrail('', 5)).toEqual([5])
    expect(serializeTrail([5])).toBeNull()
  })

  it('đọc và ghi qua lại, mã gốc không đi vào chuỗi', () => {
    expect(parseTrail('7,9', 5)).toEqual([5, 7, 9])
    expect(serializeTrail([5, 7, 9])).toBe('7,9')
  })

  it('bỏ phần tử lạ: chữ, số âm, số lẻ, trùng, trùng mã gốc', () => {
    expect(parseTrail('abc,-3,1.5,0,7,7,5,9', 5)).toEqual([5, 7, 9])
  })

  it('cắt ở trần 10 tầng', () => {
    const raw = Array.from({ length: 30 }, (_, i) => i + 100).join(',')
    expect(parseTrail(raw, 1)).toHaveLength(MAX_TRAIL_LENGTH)
  })

  it('pushTrail không thêm mã đã có và không vượt trần', () => {
    expect(pushTrail([1, 2], 2)).toEqual([1, 2])
    expect(pushTrail([1, 2], 3)).toEqual([1, 2, 3])
    const full = Array.from({ length: MAX_TRAIL_LENGTH }, (_, i) => i + 1)
    expect(pushTrail(full, 99)).toBe(full)
    expect(canPush(full, 99)).toBe(false)
    expect(canPush([1, 2], 2)).toBe(false)
    expect(canPush([1, 2], 3)).toBe(true)
  })

  it('cutTrail quay lại một tầng và cắt đuôi', () => {
    expect(cutTrail([1, 2, 3, 4], 1)).toEqual([1, 2])
    expect(cutTrail([1, 2, 3], 0)).toEqual([1])
    expect(cutTrail([1, 2], 9)).toEqual([1, 2])
  })
})
