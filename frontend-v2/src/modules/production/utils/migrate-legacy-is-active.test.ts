import { describe, expect, it } from 'vitest'

import { migrateLegacyIsActive } from '../utils/migrate-legacy-is-active'

describe('migrateLegacyIsActive (liên kết cũ của ô Trạng thái)', () => {
  const run = (qs: string) => migrateLegacyIsActive(new URLSearchParams(qs))?.toString()

  it('không có is_active thì không đổi gì', () => {
    expect(run('search=abc')).toBeUndefined()
  })
  it('true thành Đang dùng (1), false thành Ngưng (3), giữ tham số khác', () => {
    expect(run('is_active=true&search=a')).toBe('search=a&biz_status=1')
    expect(run('is_active=false')).toBe('biz_status=3')
  })
  it('không đè biz_status đã chọn; giá trị lạ chỉ bị bỏ', () => {
    expect(run('is_active=true&biz_status=2')).toBe('biz_status=2')
    expect(run('is_active=abc')).toBe('')
  })
})
