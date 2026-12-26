/** 404 hay 403 (không có, hoặc ngoài phạm vi) mới là không tìm thấy; lỗi khác (502, mất mạng) là máy chủ chưa trả lời được. */
export function isNotFound(error: unknown): boolean {
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  return status === 404 || status === 403
}
