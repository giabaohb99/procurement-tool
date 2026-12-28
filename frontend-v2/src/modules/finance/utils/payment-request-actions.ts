import type { Payable } from '../types/payable'
import type { PaymentRequest } from '../types/payment-request'

/**
 * Nút *Ghi nhận đã chi* (plan Sản xuất điều 56). Máy chủ mới trả `can_pay` đã tính trạng thái và phạm vi (vai giới hạn
 * nguồn như bên Sản xuất luôn false); máy chủ cũ chưa trả thì giữ luật cũ để vai Thu mua, Kế toán thấy nút như trước.
 */
export function canPayRequest(req: Pick<PaymentRequest, 'status' | 'can_pay'>, canWrite: boolean): boolean {
  return req.can_pay ?? (req.status === 'approved' && canWrite)
}

/** Nút *Hoàn tiền* của phiếu trả trước đã chi: theo `can_refund` khi có, không thì luật cũ (còn tiền treo và có quyền ghi). */
export function canRefundRequest(
  req: Pick<PaymentRequest, 'can_refund'>,
  showPrepayCard: boolean,
  hangingTotal: number,
  canWrite: boolean,
): boolean {
  if (!showPrepayCard) return false
  return req.can_refund ?? (hangingTotal > 0.01 && canWrite)
}

/**
 * Ngày hóa đơn điền sẵn cho dòng phiếu lập từ một khoản công nợ. Chỉ khoản Gia công: máy chủ lấy đúng ngày hóa đơn ghi ở lần
 * nhập sinh ra khoản (chưa ghi thì rỗng). Hàng mua giữ trống như cũ, vì máy chủ còn lùi về ngày nhận hàng khi thiếu ngày.
 */
export function prefillInvoiceDate(row: Pick<Payable, 'source_type' | 'invoice_date'>): string {
  return row.source_type === 'production' ? row.invoice_date || '' : ''
}
