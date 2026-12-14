import { describe, expect, it } from 'vitest'

import { getFirstErrorMessage } from './form-invalid-toast'

describe('getFirstErrorMessage', () => {
  it('lấy câu lỗi của ô đầu tiên có câu', () => {
    expect(getFirstErrorMessage({ code: { type: 'validate', message: 'Mã HH00002 đã có ở mã hàng khác' } })).toBe(
      'Mã HH00002 đã có ở mã hàng khác',
    )
  })

  it('bỏ qua ô không có câu, tìm xuống ô lồng', () => {
    const errors = { name: { type: 'required', message: '' }, lines: [{ qty: { type: 'min', message: 'SL phải > 0' } }] }
    expect(getFirstErrorMessage(errors as never)).toBe('SL phải > 0')
  })

  it('không có câu nào thì trả chuỗi rỗng', () => {
    expect(getFirstErrorMessage({})).toBe('')
    expect(getFirstErrorMessage(undefined)).toBe('')
  })
})
