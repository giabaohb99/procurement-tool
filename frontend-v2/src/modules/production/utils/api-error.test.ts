import { describe, expect, it } from 'vitest'

import { httpStatusOf, isToleranceConflict } from './api-error'

const apiError = (status: number, message: string) => ({
  response: { status, data: { success: false, error: { code: 'HTTP_' + status, message } } },
})

describe('isToleranceConflict', () => {
  it('409 vượt dung sai (câu của record_receipt) thì mở ô nhận dư', () => {
    expect(
      isToleranceConflict(
        apiError(409, 'Tổng SL NCC làm (1100) vượt dung sai 5% của lệnh (1000): Kinh doanh đồng ý nhận dư thì bấm nhận dư'),
      ),
    ).toBe(true)
  })

  it('409 kho NCC thiếu vật tư thì KHÔNG mở ô nhận dư — tick nhận dư cũng không gỡ được lỗi đó', () => {
    expect(isToleranceConflict(apiError(409, 'Kho NCC không đủ vật tư CHAI01 để trừ theo định mức'))).toBe(false)
  })

  it('cùng câu chữ nhưng mã khác 409 thì không phải ca nhận dư', () => {
    expect(isToleranceConflict(apiError(422, 'vượt dung sai'))).toBe(false)
  })

  it('lỗi mạng / lỗi lạ không có response thì không phải 409', () => {
    expect(isToleranceConflict(new Error('Network Error'))).toBe(false)
    expect(isToleranceConflict(null)).toBe(false)
    expect(isToleranceConflict('chuỗi')).toBe(false)
  })
})

describe('httpStatusOf', () => {
  it('đọc mã HTTP; status không phải số thì undefined', () => {
    expect(httpStatusOf(apiError(409, 'x'))).toBe(409)
    expect(httpStatusOf({ response: { status: '409' } })).toBeUndefined()
    expect(httpStatusOf(undefined)).toBeUndefined()
  })
})
