import { describe, expect, it } from 'vitest'

import { readReceiptFailure } from './receiving-api'

describe('readReceiptFailure (bao-CR-810)', () => {
  it('reads the blocked confirm step with its document, errors and warnings', () => {
    const failure = readReceiptFailure({
      response: {
        data: {
          success: false,
          error: {
            code: 'receipt_blocked',
            message: 'Phiếu nháp PN0009 chưa xác nhận được',
            details: { doc_no: 'PN0009', errors: ['Thiếu lô'], warnings: ['Lệch đơn vị'], sync_errors: ['Chưa ghi ĐMH'] },
          },
        },
      },
    })
    expect(failure).toEqual({
      message: 'Phiếu nháp PN0009 chưa xác nhận được',
      docNo: 'PN0009',
      blocked: true,
      errors: ['Thiếu lô'],
      warnings: ['Lệch đơn vị', 'Chưa ghi ĐMH'],
    })
  })

  it('uses the same sentence as the shared toast for any other failure, details of a 422 included', () => {
    const failure = readReceiptFailure({
      response: { data: { success: false, error: { code: 'http_400', message: 'Kho nhận không tồn tại' } } },
    })
    expect(failure).toMatchObject({ message: 'Kho nhận không tồn tại', blocked: false, docNo: '', errors: [] })
    //  Rớt mạng: không có phản hồi, câu như toast chung chứ không phải câu tự đặt.
    expect(readReceiptFailure({ message: 'Network Error' }).message).toBe('Network Error')
    expect(readReceiptFailure(null).message).toBe('Có lỗi xảy ra, vui lòng thử lại')
  })
})
