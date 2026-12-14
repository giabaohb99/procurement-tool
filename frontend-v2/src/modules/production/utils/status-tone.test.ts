import { describe, expect, it } from 'vitest'

import { PRODUCT_STATUS_CHANGE_STATE_CODE as S } from '@/shared/constants/statuses'
import { getDecisionTone, getProductStatusTone } from './status-tone'

describe('getProductStatusTone', () => {
  it('bốn trạng thái dựng sẵn theo mã', () => {
    expect(getProductStatusTone('ACTIVE', false)).toContain('emerald')
    expect(getProductStatusTone('PAUSED', false)).toContain('amber')
    expect(getProductStatusTone('DISCONTINUED', true)).toContain('rose')
  })

  it('trạng thái tự khai theo cờ còn dùng, không rõ thì màu chữ thường', () => {
    expect(getProductStatusTone('X', true)).toContain('emerald')
    expect(getProductStatusTone('X', false)).toContain('slate')
    expect(getProductStatusTone(undefined, undefined)).toBe('text-foreground')
  })
})

describe('getDecisionTone', () => {
  it('ba quyết định của người duyệt có nhãn và màu riêng', () => {
    expect(getDecisionTone(S.APPLIED)?.label).toBe('Duyệt')
    expect(getDecisionTone(S.RETURNED)?.className).toContain('amber')
    expect(getDecisionTone(S.REJECTED)?.className).toContain('rose')
  })

  it('người gửi tự hủy cũng là Hủy bỏ màu đỏ, chờ duyệt chưa có bước xử lý', () => {
    expect(getDecisionTone(S.CANCELLED)).toEqual(getDecisionTone(S.REJECTED))
    expect(getDecisionTone(S.PENDING)).toBeNull()
  })
})
