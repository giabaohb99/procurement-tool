import { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const toastError = vi.hoisted(() => vi.fn())
vi.mock('sonner', () => ({ toast: { error: toastError } }))

import { httpClient } from './http-client'
import { OFFLINE_SAVE_MESSAGE, OFFLINE_SAVE_TOAST_ID } from './response-envelope'

//  Adapter giả: không tới được máy chủ thì axios ném lỗi *Network Error*, không có `response`.
const offline = (config: InternalAxiosRequestConfig) =>
  Promise.reject(new AxiosError('Network Error', AxiosError.ERR_NETWORK, config))

//  Máy chủ có trả lời lỗi kèm phong bì.
const serverError = (config: InternalAxiosRequestConfig) =>
  Promise.reject(
    new AxiosError('Request failed with status code 409', 'ERR_BAD_REQUEST', config, null, {
      status: 409,
      statusText: 'Conflict',
      headers: {},
      config,
      data: { success: false, error: { message: 'Đơn đã đóng' } },
    }),
  )

beforeEach(() => toastError.mockClear())

describe('http-client báo lỗi lệnh ghi', () => {
  it('mất mạng: câu tiếng Việt, id chung để phân hệ báo cùng câu thì chỉ hiện một', async () => {
    await expect(httpClient.post('/x', {}, { adapter: offline })).rejects.toBeInstanceOf(AxiosError)
    expect(toastError).toHaveBeenCalledTimes(1)
    expect(toastError).toHaveBeenCalledWith(OFFLINE_SAVE_MESSAGE, { id: OFFLINE_SAVE_TOAST_ID })
  })

  it('máy chủ có trả lời lỗi: giữ nguyên câu máy chủ, không gắn id mất kết nối', async () => {
    await expect(httpClient.patch('/x', {}, { adapter: serverError })).rejects.toBeInstanceOf(AxiosError)
    expect(toastError).toHaveBeenCalledWith('Đơn đã đóng', undefined)
  })

  it('lệnh đọc mất mạng: không tự báo, màn tự hiện trạng thái lỗi', async () => {
    await expect(httpClient.get('/x', { adapter: offline })).rejects.toBeInstanceOf(AxiosError)
    expect(toastError).not.toHaveBeenCalled()
  })
})
