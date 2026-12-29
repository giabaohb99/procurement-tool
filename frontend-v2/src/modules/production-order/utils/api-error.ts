/** 404 hay 403 (không có, hoặc ngoài phạm vi) mới là không tìm thấy; lỗi khác (502, mất mạng) là máy chủ chưa trả lời được. */
export function isNotFound(error: unknown): boolean {
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  return status === 404 || status === 403
}

/** Đơn vừa có người khác sửa, `content_version` gửi lên đã cũ (A1 chốt L25). Phân biệt với 409 khác như đơn đã gửi duyệt. */
export function isStaleDocument(error: unknown): boolean {
  const response = (error as { response?: { status?: number; data?: { error?: { code?: string } } } })?.response
  return response?.status === 409 && response.data?.error?.code === 'stale_document'
}
