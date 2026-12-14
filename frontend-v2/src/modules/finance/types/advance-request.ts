/**
 * Phiếu đề nghị tạm ứng thu mua (PĐNTU) — mẫu 001/BM/PKT.
 *
 * Trạng thái và hình thức tạm ứng là SỐ (luật R2); nhãn lấy từ `status_label` / `payment_method_label` máy chủ trả kèm,
 * mã lấy từ `ADVANCE_STATUS_CODE` / `ADVANCE_PAYMENT_METHOD_CODE` sinh sẵn ở `shared/constants/statuses.ts`.
 */
export interface AdvanceRequestLine {
  id: number
  /** 0 = chi cho cả đơn; khác 0 = chi cho đúng một dòng hàng của đơn. */
  po_item_id: number
  product_code: string
  product_name: string
  description: string
  amount: number
  note: string
}

export interface AdvanceRequestSummary {
  id: number
  code: string
  po_id: number
  po_code: string
  supplier_code: string
  supplier_name: string
  company_id: number
  request_date: string
  content: string
  payment_method: number
  payment_method_label: string
  bank_account_name: string
  bank_account_no: string
  bank_name: string
  total: number
  note: string
  reject_reason: string
  status: number
  status_label: string
  created_by: number
  created_by_name: string
  created_at: string
  updated_at: string
  approved_by_name: string
  approved_at: string | null
  paid_by_name: string
  paid_at: string | null
  /** Đã cấn trừ trên các phiếu đề nghị thanh toán còn hiệu lực. */
  settled_amount: number
  /** Còn cấn trừ được — chỉ khác 0 khi phiếu Đã thanh toán. */
  available_amount: number
}

export interface AdvanceRequest extends AdvanceRequestSummary {
  lines: AdvanceRequestLine[]
  /** Người đang xem được duyệt / từ chối phiếu này không: người lập không tự quyết phiếu của mình. */
  can_decide?: boolean
}

export interface AdvanceRequestPrint extends AdvanceRequest {
  company: { name?: string; address?: string; tax_code?: string }
  created_by_position: string
  created_by_dept: string
  dept_manager: string
}

export interface AdvanceLineInput {
  po_item_id: number
  description: string
  amount: number
  note: string
}

export interface AdvanceRequestInput {
  request_date: string
  content: string
  payment_method: number
  bank_account_name: string
  bank_account_no: string
  bank_name: string
  note: string
  lines: AdvanceLineInput[]
}

/** Tổng hợp tạm ứng của một đơn mua hàng (`GET /api/advance-requests/by-order`). */
export interface OrderAdvanceSummary {
  items: AdvanceRequest[]
  total_requested: number
  total_paid: number
  total_settled: number
  total_available: number
}

/** Phần đầu + dòng hàng của đơn để chọn khi lập phiếu. */
export interface AdvanceOrderLines {
  id: number
  code: string
  supplier_code: string
  supplier_name: string
  company_id: number
  status: string
  nspt: string
  items: {
    id: number
    product_code: string
    product_name: string
    unit: string
    qty_order: number
    amount: number
  }[]
}

/** Khối "Đã tạm ứng" của một phiếu đề nghị thanh toán. */
export interface AdvanceSettlement {
  items: {
    advance_id: number
    code: string
    request_date: string
    content: string
    po_code: string
    advance_total: number
    amount: number
  }[]
  advance_total: number
  /** Tổng đề nghị thanh toán trừ tổng cấn trừ: dương = còn phải chi, âm = phải hoàn lại công ty. */
  net_amount: number
  remaining_to_pay: number
  refund_to_company: number
}

export interface AdvanceOffsetInput {
  advance_id: number
  amount: number
}

/** Loại mẫu in: Nội bộ in đủ tên người; Thuế để trống tên người đề nghị, chức vụ và tên dưới chữ ký. */
export type AdvancePrintTemplate = 'noi-bo' | 'thue'
