/** Hai chứng từ có nút Nhân bản (plan điều 58). */
export type CopyDocumentKind = 'request' | 'order'

/** Tiêu đề hộp hỏi lại, dùng chung cho trang chi tiết và danh sách. */
export function copyConfirmTitle(kind: CopyDocumentKind): string {
  return kind === 'request' ? 'Nhân bản yêu cầu' : 'Nhân bản đơn hàng'
}

/** Câu hỏi lại trước khi nhân bản, dùng chung cho nút ở trang chi tiết và nút ở danh sách. */
export function copyConfirmMessage(kind: CopyDocumentKind, code?: string): string {
  if (kind === 'request') {
    return (
      `Bạn chắc chắn muốn nhân bản ${code ? `yêu cầu "${code}"` : 'yêu cầu này'}?\n\n` +
      'Hệ thống sẽ tạo một yêu cầu MỚI ở trạng thái Nháp, ngày yêu cầu là hôm nay. ' +
      'Ngày yêu cầu sẵn kho của các dòng để trống, phải nhập lại trước khi gửi duyệt.'
    )
  }
  return (
    `Bạn chắc chắn muốn nhân bản ${code ? `đơn "${code}"` : 'đơn này'}?\n\n` +
    'Hệ thống sẽ tạo một đơn MỚI ở trạng thái Nháp, ngày đơn là hôm nay. ' +
    'Dòng của đơn mới không gắn với yêu cầu cũ; muốn gắn thì lên đơn từ thẻ Chờ lên đơn.'
  )
}
