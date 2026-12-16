import { extractErrorMessage } from '@/core/api'

/** Đọc thân lỗi dạng tệp (`responseType: 'blob'`) thành câu của máy chủ; không đọc được thì trả chuỗi rỗng. */
async function readBlobMessage(blob: Blob): Promise<string> {
  try {
    const body = JSON.parse(await blob.text()) as { error?: { message?: string }; message?: string; detail?: unknown }
    const message = body.error?.message ?? body.message
    return typeof message === 'string' ? message : typeof body.detail === 'string' ? body.detail : ''
  } catch {
    return ''
  }
}

/**
 * Câu báo khi tải tệp Excel thất bại. Tải tệp đi bằng `responseType: 'blob'` nên thân lỗi cũng là một blob: không bóc ra thì
 * câu *quá 5.000 dòng, hãy thu hẹp bộ lọc* của máy chủ bị thay bằng câu chung của axios. 403 báo thiếu quyền xuất bằng lời thường.
 */
export async function getExportErrorMessage(error: unknown): Promise<string> {
  const response = (error as { response?: { status?: number; data?: unknown } } | null)?.response
  if (response?.data instanceof Blob) {
    const message = await readBlobMessage(response.data)
    if (message) return message
  }
  if (response?.status === 403) return 'Bạn chưa được cấp quyền xuất dữ liệu này.'
  return extractErrorMessage(error)
}
