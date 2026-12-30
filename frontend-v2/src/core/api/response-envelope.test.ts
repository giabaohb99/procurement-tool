import { describe, expect, it } from 'vitest'

import {
  describeAxiosStatusMessage,
  extractErrorMessage,
  OFFLINE_LOAD_MESSAGE,
  OFFLINE_SAVE_MESSAGE,
} from './response-envelope'

const FALLBACK = 'Có lỗi xảy ra, vui lòng thử lại'

describe('extractErrorMessage', () => {
  it('ưu tiên thông điệp trong phong bì lỗi của backend', () => {
    const error = {
      message: 'Request failed with status code 400',
      response: {
        data: {
          success: false,
          error: { code: 'VALIDATION', message: 'Ngày giao không được ở quá khứ' },
          message: 'Bad Request',
        },
      },
    }
    // Câu của axios ("Request failed…") tuyệt đối không được lọt ra toast.
    expect(extractErrorMessage(error)).toBe('Ngày giao không được ở quá khứ')
  })

  it('không có error.message thì lấy message ở thân phản hồi', () => {
    const error = { response: { data: { message: 'Phiên đăng nhập đã hết hạn' } } }
    expect(extractErrorMessage(error)).toBe('Phiên đăng nhập đã hết hạn')
  })

  it('lỗi mạng (không có phản hồi) thì lấy message của axios', () => {
    expect(extractErrorMessage({ message: 'Network Error' })).toBe('Network Error')
  })

  it('không đọc được gì thì trả câu mặc định tiếng Việt', () => {
    expect(extractErrorMessage(null)).toBe(FALLBACK)
    expect(extractErrorMessage(undefined)).toBe(FALLBACK)
    expect(extractErrorMessage('vỡ ở đâu đó')).toBe(FALLBACK)
    expect(extractErrorMessage({})).toBe(FALLBACK)
    expect(extractErrorMessage({ response: { data: {} } })).toBe(FALLBACK)
  })

  it('thông điệp rỗng bị coi như không có, rơi xuống mức dưới', () => {
    const error = {
      message: 'Network Error',
      response: { data: { error: { message: '' } } },
    }
    expect(extractErrorMessage(error)).toBe('Network Error')
  })

  //  bao-CR-538: backend tự viết câu tiếng Việt cho 422 — không nối details tiếng Anh vào sau.
  it('lỗi 422 có câu tiếng Việt thì hiện đúng câu đó, không ghép details', () => {
    const error = {
      response: {
        data: {
          success: false,
          error: {
            code: 'validation_error',
            message: 'Ô "Mục đích" tối đa 355 ký tự (đang nhập 412)',
            details: [{ loc: ['body', 'purpose'], msg: 'String should have at most 355 characters' }],
          },
        },
      },
    }
    expect(extractErrorMessage(error)).toBe('Ô "Mục đích" tối đa 355 ký tự (đang nhập 412)')
  })

  it('backend cũ trả câu trơn "Dữ liệu không hợp lệ" thì vẫn ghép details', () => {
    const error = {
      response: {
        data: {
          error: {
            message: 'Dữ liệu không hợp lệ',
            details: [{ loc: ['body', 'purpose'], msg: 'String should have at most 355 characters' }],
          },
        },
      },
    }
    expect(extractErrorMessage(error)).toBe(
      'Dữ liệu không hợp lệ (purpose: String should have at most 355 characters)',
    )
  })

  //  bao-CR-810 (biên bản 21/12/2026): dev khởi động lại giữa chừng, nginx trả 502 thân HTML, màn hiện nguyên câu tiếng Anh.
  it('a 502 without an envelope becomes a Vietnamese retry message, never the axios sentence', () => {
    const error = { message: 'Request failed with status code 502', response: { status: 502, data: '<html>Bad Gateway</html>' } }
    const message = extractErrorMessage(error)
    expect(message).toContain('chờ ít giây rồi bấm lại')
    expect(message).not.toContain('Request failed')
  })

  it('maps other bare status codes and keeps the envelope message when there is one', () => {
    expect(extractErrorMessage({ message: 'Request failed with status code 500' })).toContain('mã 500')
    expect(extractErrorMessage({ message: 'Request failed with status code 418' })).toContain('mã 418')
    const withEnvelope = {
      message: 'Request failed with status code 503',
      response: { data: { success: false, error: { message: 'Hệ thống đang bận, thử lại sau' } } },
    }
    expect(extractErrorMessage(withEnvelope)).toBe('Hệ thống đang bận, thử lại sau')
  })

  it('leaves unrelated axios sentences alone', () => {
    expect(describeAxiosStatusMessage('Network Error')).toBe('')
    expect(describeAxiosStatusMessage('Request failed with status code 50')).toBe('')
    expect(describeAxiosStatusMessage(undefined)).toBe('')
  })
})

describe('lỗi mất kết nối', () => {
  const offline = (method: string) => ({ isAxiosError: true, message: 'Network Error', config: { method } })

  it('lỗi axios không có phản hồi: lệnh ghi và lệnh đọc mỗi loại một câu tiếng Việt', () => {
    expect(extractErrorMessage(offline('post'))).toBe(OFFLINE_SAVE_MESSAGE)
    expect(extractErrorMessage(offline('PATCH'))).toBe(OFFLINE_SAVE_MESSAGE)
    expect(extractErrorMessage(offline('get'))).toBe(OFFLINE_LOAD_MESSAGE)
  })

  it('có phản hồi, hết giờ chờ hay không phải lỗi axios thì giữ câu cũ', () => {
    expect(extractErrorMessage({ ...offline('post'), response: { data: { error: { message: 'Đơn đã đóng' } } } })).toBe('Đơn đã đóng')
    expect(extractErrorMessage({ isAxiosError: true, message: 'timeout of 1000ms exceeded', config: { method: 'post' } })).toBe(
      'timeout of 1000ms exceeded',
    )
    expect(extractErrorMessage({ message: 'Network Error' })).toBe('Network Error')
  })
})
