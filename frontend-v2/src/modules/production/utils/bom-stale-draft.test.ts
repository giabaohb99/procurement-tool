import { describe, expect, it } from 'vitest'

import { getStaleDraftMessage, STALE_DRAFT_PREFIX } from './bom-stale-draft'

const conflict = (status: number, message: string) => ({ response: { status, data: { success: false, error: { message } } } })

describe('getStaleDraftMessage', () => {
  it('nhận câu 409 của chữ ký dòng và trả nguyên câu', () => {
    const message = `${STALE_DRAFT_PREFIX} Nguyễn A sửa lúc 09:30 15/12, hãy mở lại bản mới rồi sửa tiếp`
    expect(getStaleDraftMessage(conflict(409, message))).toBe(message)
  })
  it('409 hết chờ khóa hoặc mã khác thì không phải xung đột chữ ký', () => {
    expect(getStaleDraftMessage(conflict(409, 'Đang có người khác lưu định mức, thử lại sau ít giây'))).toBeNull()
    expect(getStaleDraftMessage(conflict(400, `${STALE_DRAFT_PREFIX} X`))).toBeNull()
    expect(getStaleDraftMessage(null)).toBeNull()
    expect(getStaleDraftMessage(new Error('mạng'))).toBeNull()
  })
})
