import { humanizePermissionMessage } from '@/core/authorization/permission-message'

/**
 * Backend FastAPI bọc MỌI response trong một "phong bì" thống nhất:
 *   thành công: { success: true,  message, data }
 *   thất bại:   { success: false, error: { code, message, details } }
 * Kể cả HTTPException và lỗi validate cũng được global handler ép về dạng này.
 */

export interface SuccessEnvelope<T> {
  success: true
  message?: string
  data: T
}

export interface ErrorEnvelope {
  success: false
  error: { code?: string; message: string; details?: unknown }
}

export type ApiEnvelope<T> = SuccessEnvelope<T> | ErrorEnvelope

/** Không tới được máy chủ (mất mạng): axios chỉ có câu *Network Error*, không có phản hồi. */
export const OFFLINE_SAVE_MESSAGE = 'Mất kết nối, thao tác có thể chưa thực hiện được. Kiểm tra lại rồi hãy làm tiếp.'
export const OFFLINE_LOAD_MESSAGE = 'Không tải được vì mất kết nối. Kiểm tra mạng.'
/** Id chung của thông báo mất kết nối khi ghi: http-client và phân hệ cùng báo thì chỉ hiện một. */
export const OFFLINE_SAVE_TOAST_ID = 'offline-save'

/**
 * Lỗi axios không có phản hồi vì mất mạng: lệnh ghi và lệnh đọc mỗi loại một câu tiếng Việt. Lỗi có phản hồi, hết giờ
 * chờ, hay đối tượng không phải lỗi axios thì trả `''` để giữ câu cũ.
 */
export function describeOfflineError(error: unknown): string {
  const err = error as { isAxiosError?: boolean; response?: unknown; message?: string; config?: { method?: string } }
  if (!err?.isAxiosError || err.response || err.message !== 'Network Error') return ''
  return (err.config?.method ?? 'get').toLowerCase() === 'get' ? OFFLINE_LOAD_MESSAGE : OFFLINE_SAVE_MESSAGE
}

//  Câu trơn của backend trước bao-CR-538 — gặp câu này mới cần ghép `details`.
const LEGACY_VALIDATION_MESSAGE = 'Dữ liệu không hợp lệ'

/**
 * Thông điệp lỗi ưu tiên: error.message > message > message của axios > câu mặc định.
 *
 * bao-CR-538: backend nay tự viết câu tiếng Việt chỉ đúng ô sai cho lỗi 422 (vd "Ô "Mục đích"
 * tối đa 355 ký tự (đang nhập 412)"), nên KHÔNG nối thêm `details` tiếng Anh của Pydantic nữa.
 * Chỉ khi backend cũ còn trả câu trơn "Dữ liệu không hợp lệ" mới ghép `details` cho đỡ mù.
 */
export function extractErrorMessage(error: unknown): string {
  const fallback = 'Có lỗi xảy ra, vui lòng thử lại'
  if (!error || typeof error !== 'object') return fallback
  const offline = describeOfflineError(error)
  if (offline) return offline

  const err = error as {
    response?: {
      data?: Partial<ErrorEnvelope> & {
        message?: string
        error?: {
          code?: string
          message?: string
          details?: unknown
        }
      }
    }
    message?: string
  }

  const errObj = err.response?.data?.error
  const legacyMessage = !errObj?.message || errObj.message === LEGACY_VALIDATION_MESSAGE
  if (legacyMessage && errObj?.details && Array.isArray(errObj.details) && errObj.details.length > 0) {
    const detailMsgs = errObj.details
      .map((d: { loc?: unknown[]; msg?: string }) => {
        const field = Array.isArray(d.loc)
          ? d.loc.filter((x) => x !== 'body').join('.')
          : ''
        return field ? `${field}: ${d.msg}` : d.msg || ''
      })
      .filter(Boolean)
    if (detailMsgs.length > 0) {
      return `${errObj.message || LEGACY_VALIDATION_MESSAGE} (${detailMsgs.join('; ')})`
    }
  }

  //  N6: câu 403 kỹ thuật (*Không có quyền: approve stock_doc*) đổi sang câu người dùng đọc được.
  const message = errObj?.message || err.response?.data?.message || describeAxiosStatusMessage(err.message) || err.message
  return humanizePermissionMessage(message || fallback)
}

const AXIOS_STATUS_MESSAGE = /^Request failed with status code (\d{3})$/

/**
 * bao-CR-810 (biên bản 21/12/2026, L1): phản hồi KHÔNG có phong bì (502 của nginx / Cloudflare khi máy chủ khởi động lại,
 * thân là trang HTML) thì axios chỉ có câu tiếng Anh *Request failed with status code 502*. Đổi sang câu tiếng Việt theo mã.
 * Câu khác giữ nguyên (*Network Error* của lỗi mất mạng thật đã đổi ở `describeOfflineError`). Trả `''` khi không phải câu đó.
 */
export function describeAxiosStatusMessage(message: string | undefined): string {
  const match = AXIOS_STATUS_MESSAGE.exec(message ?? '')
  if (!match) return ''
  const status = Number(match[1])
  if (status === 502 || status === 503 || status === 504) {
    return 'Máy chủ đang bận hoặc đang khởi động lại, chờ ít giây rồi bấm lại. Dữ liệu bạn gõ vẫn còn.'
  }
  if (status === 401) return 'Phiên đăng nhập đã hết hạn, hãy đăng nhập lại.'
  if (status === 403) return 'Bạn chưa được cấp quyền làm việc này.'
  if (status === 404) return 'Không tìm thấy dữ liệu, có thể đã bị xóa. Tải lại trang rồi thử lại.'
  if (status === 413) return 'Dữ liệu gửi lên quá lớn.'
  if (status === 429) return 'Đã vượt giới hạn số lần gọi, chờ một lúc rồi thử lại.'
  if (status >= 500) return `Máy chủ gặp lỗi (mã ${status}). Thử lại sau ít phút; vẫn lỗi thì báo quản trị.`
  return `Yêu cầu không thực hiện được (mã ${status}). Tải lại trang rồi thử lại.`
}
