import { apiDelete, apiGet, apiPatch, apiPost, httpClient, type SuccessEnvelope } from '@/core/api'
import type {
  PurchaseOrderDelivery,
  PurchaseOrderDetail,
  PurchaseOrderImportCost,
  PurchaseOrderItem,
} from '../types/purchase-order-detail'
import type { PurchasingPrintData } from '../types/purchasing-print'

const BASE_URL = '/api/purchase-orders'

/** Dòng hàng gửi lên khi tạo/sửa — chỉ các cột người dùng nhập. */
export interface PurchaseOrderItemPayload
  extends Pick<
    PurchaseOrderItem,
    | 'product_code'
    | 'product_name'
    | 'invoice_name'
    | 'item_group'
    | 'spec'
    | 'fg_code'
    | 'fg_name'
    | 'invoice_no'
    | 'invoice_date'
    | 'document_delivery_date'
    | 'supplier_ready'
    | 'required_date'
    | 'expected_date'
    | 'unit'
    | 'qty_request'
    | 'qty_order'
    | 'price'
    | 'vat'
    | 'warehouse_code'
    | 'note'
    | 'currency'
    | 'exchange_rate'
    | 'weight_kg'
    | 'dimension'
  > {
  id?: number
  deliveries: PurchaseOrderDelivery[]
  /** bao-CR-810: id lần giao người dùng xóa (máy chủ chỉ xóa lần giao kho thêm khi id nằm ở đây). */
  delete_delivery_ids?: number[]
}

/**
 * Khoản chi phí gửi lên — bao-CR-453: bỏ `amount`/`exchange_rate` cũ, thay bằng
 * ba giai đoạn. Backend vẫn chấp nhận `amount` cho đơn cũ nhưng frontend không gửi.
 */
export type PurchaseOrderImportCostPayload = Pick<
  PurchaseOrderImportCost,
  | 'id'
  | 'cost_type'
  | 'description'
  | 'supplier_code'
  | 'supplier_name'
  | 'currency'
  | 'estimate_amount'
  | 'estimate_rate'
  | 'provisional_amount'
  | 'provisional_rate'
  | 'final_amount'
  | 'final_rate'
  | 'vat'
  | 'allocation_method'
  | 'allocation_target'
  | 'manual_allocation'
  | 'invoice_no'
  | 'invoice_date'
  | 'payment_due_date'
  | 'note'
>

export interface PurchaseOrderPayload {
  misa_code: string
  pr_code: string
  survey_code: string
  company_id: number
  supplier_code: string
  supplier_name: string
  department: string
  nspt: string
  /** bao-CR-499 — người được chọn duyệt (0 = chưa chọn); sau Duyệt backend tự ghi người thực duyệt. */
  approver_employee_id?: number
  /** bao-CR-785 — chỉ gửi khi đơn KHÔNG có YCMH nguồn; 0 = phòng thu mua mặc định. */
  handler_dept_id?: number
  order_date: string
  vat_rate: number
  payment_terms: string
  /** bao-CR-321 */
  inspection_days: number
  return_days: number
  invoice_deadline: string
  /** bao-CR-319 */
  order_type: number
  currency: string
  exchange_rate: number
  customs_decl_no: string
  customs_decl_date: string
  is_urgent: boolean
  note: string
  items: PurchaseOrderItemPayload[]
  import_costs: PurchaseOrderImportCostPayload[]
}

/** bao-CR-321 — điều khoản đã gộp đơn -> NCC -> mặc định, backend trả ở endpoint in. */
/** Sửa giá sau duyệt — một dòng gửi đủ ba số; máy chủ tự so với số đang lưu, dòng không đổi bị bỏ qua. */
export interface PurchaseOrderRepriceLine {
  id: number
  qty_order: number
  price: number
  vat: number
}

export interface PurchaseOrderRepricePayload {
  items: PurchaseOrderRepriceLine[]
}

export interface PurchaseOrderPrintTerms {
  inspection_days: number
  return_days: number
  /** Dạng hai chữ số ("07") vì bản in ghi "trong vòng 07 ngày". */
  inspection_days_label: string
  return_days_label: string
  invoice_deadline: string
}

/**
 * Tầng API của Đơn mua hàng.
 *
 * Luồng trạng thái: `draft` → submit → `submitted` → approve → `approved`
 * → (nhận hàng) `partial`/`received` → complete → `completed` (reopen mở lại).
 * Nhánh phụ: return (`rejected`, sửa & gửi lại được), reject/cancel
 * (`cancelled`, khóa đơn).
 */
/**
 * Dữ liệu cho bản in: đơn + hồ sơ công ty / NCC / kho mà bản in cần nhưng bản
 * chi tiết không trả (địa chỉ, MST, mail nhận hóa đơn…).
 */
export interface PurchaseOrderPrintData extends PurchaseOrderDetail {
  company: {
    name?: string
    address?: string
    tax_code?: string
    invoice_email?: string
  }
  supplier: {
    name?: string
    address?: string
    tax_code?: string
    payment_terms?: string
  }
  warehouse: { code?: string; name?: string; address?: string }
  /** Mã kho -> tên kho, cho cột "Tên kho nhập". */
  wh_names: Record<string, string>
  /** bao-CR-321 — thiếu (bản backend cũ) thì bản in dùng mặc định. */
  print_terms?: PurchaseOrderPrintTerms
  /**
   * Họ tên + ảnh chữ ký cho các ô ký. Đơn chưa duyệt thì `approver_*` rỗng,
   * còn ô "Người nhận" không có ở đây vì luôn ký tươi lúc giao nhận.
   */
  signers?: PurchaseOrderSigners
}

export interface PurchaseOrderSigners {
  creator_name: string
  creator_signature: string
  approver_name: string
  approver_signature: string
  /** bao-CR-490: trưởng phòng theo hồ sơ phòng ban — ô ký khi người in chọn "Ký: trưởng phòng". */
  dept_head_name?: string
  dept_head_signature?: string
}

/** bao-CR-794 — thân lệnh Sửa giá sau duyệt: chỉ cần gửi các dòng ĐỔI giá. */
export interface PurchaseOrderPriceAdjustPayload {
  reason: string
  items: { id: number; price: number }[]
}

export const purchaseOrderApi = {
  getById: (id: number) => apiGet<PurchaseOrderDetail>(`${BASE_URL}/${id}`),

  getPrintData: (id: number) => apiGet<PurchaseOrderPrintData>(`${BASE_URL}/${id}/print`),

  /** duoc-CR-777 — dữ liệu "Mẫu thu mua" của bản in YCMH mở từ đơn (403/404 khi ngoài quyền / phạm vi). */
  getPurchasingPrint: (id: number) =>
    apiGet<PurchasingPrintData>(`${BASE_URL}/${id}/purchasing-print`),

  create: (payload: PurchaseOrderPayload) =>
    apiPost<PurchaseOrderDetail>(BASE_URL, payload),

  /**
   * Trả kèm `message` của máy chủ — bao-CR-810: kho vừa ghi lần nhận mà người lưu cũng sửa số nhận thì máy chủ cộng phần
   * người sửa và ghép cảnh báo vào câu báo ("Đã cập nhật. Lần giao 2: ..."). Màn phải hiện phần cảnh báo đó.
   */
  update: async (id: number, payload: PurchaseOrderPayload) => {
    const res = await httpClient.patch<SuccessEnvelope<PurchaseOrderDetail>>(
      `${BASE_URL}/${id}`,
      payload,
    )
    return { order: res.data.data, message: res.data.message ?? '' }
  },

  remove: (id: number) => apiDelete<null>(`${BASE_URL}/${id}`),

  /** Nhân bản thành đơn Nháp mới. */
  copy: (id: number) => apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/copy`, {}),

  submit: (id: number) => apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/submit`, {}),
  approve: (id: number) => apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/approve`, {}),
  complete: (id: number) => apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/complete`, {}),
  /** Mở lại đơn đã hoàn thành để xử lý tiếp (nhập số HĐ, tạo YCTT…). */
  reopen: (id: number) => apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/reopen`, {}),

  /** Bốn thao tác dưới đều cần lý do — lý do vào nhật ký thao tác. */
  reject: (id: number, reason: string) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/reject`, { reason }),
  /** Hủy duyệt: đưa đơn ĐÃ DUYỆT về Nháp để sửa rồi gửi duyệt lại (CR-108). */
  unapprove: (id: number, reason: string) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/unapprove`, { reason }),
  /**
   * bao-CR-794 — Sửa ĐƠN GIÁ của đơn đã duyệt / đã nhận hàng mà KHÔNG đưa đơn về Nháp: công nợ,
   * lịch sử mua hàng và sổ giá tính lại theo giá mới. Yêu cầu `purchase_order.approve` + lý do.
   * Trả kèm `message` của máy chủ — câu đó mang cả lời nhắc kiểm lại YCTT đang Nháp, nên màn
   * hình phải hiện NGUYÊN câu chứ không tự đặt câu cố định.
   */
  adjustPrices: async (id: number, payload: PurchaseOrderPriceAdjustPayload) => {
    const res = await httpClient.post<SuccessEnvelope<PurchaseOrderDetail>>(
      `${BASE_URL}/${id}/adjust-prices`,
      payload,
    )
    return { order: res.data.data, message: res.data.message ?? '' }
  },
  /**
   * Sửa giá sau duyệt: dòng nào KHÔNG sửa được kèm lý do (`{ item_id: lý do }`). Gác quyền Duyệt ĐMH.
   */
  getRepriceLocks: (id: number) =>
    apiGet<Record<string, string>>(`${BASE_URL}/${id}/reprice-locks`),
  /**
   * Sửa giá sau duyệt: ghi SL đặt / Đơn giá / VAT mới, đơn giữ trạng thái đã duyệt. Trả cả `message`
   * vì câu thông báo của máy chủ nói YCTT nháp nào vừa được cập nhật theo.
   */
  reprice: async (id: number, payload: PurchaseOrderRepricePayload) => {
    const res = await httpClient.post<{ message?: string; data: PurchaseOrderDetail }>(
      `${BASE_URL}/${id}/reprice`,
      payload,
    )
    return { message: res.data?.message ?? '', data: res.data?.data }
  },
  returnToCreator: (id: number, reason: string) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/return`, { reason }),
  cancel: (id: number, reason: string) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/cancel`, { reason }),

  /**
   * bao-CR-453 — Chốt giai đoạn chi phí: Dự toán → Tạm tính hoặc Tạm tính → Quyết toán.
   * Yêu cầu `purchase_order.write`. `target` là BẮT BUỘC và cố ý chỉ đi MỘT bậc: gửi đúng
   * bậc kế tiếp thì bấm hai lần liền tay lần sau ăn lỗi "đang ở giai đoạn ..." thay vì nhảy
   * thẳng lên Quyết toán và sinh công nợ.
   */
  advanceCostStage: (id: number, target: number) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/cost-stage/advance`, { target }),

  /**
   * bao-CR-453 — Mở lại giai đoạn chi phí (Tạm tính → Dự toán hoặc Quyết toán → Tạm tính).
   * Yêu cầu `purchase_order.approve` + bắt buộc có lý do; `target` là bậc muốn lùi về.
   */
  reopenCostStage: (id: number, target: number, reason: string) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/cost-stage/reopen`, { target, reason }),

  /**
   * bao-CR-469 — Quyết toán NHIỀU dòng chi phí một lượt (tick chọn hoặc chốt hết).
   * `costIds` rỗng = chốt hết các dòng chưa quyết toán của đơn. Dòng đã quyết toán rồi
   * thì backend bỏ qua, không báo lỗi.
   *
   * bao-CR-476: `importCosts` = bảng chi phí ĐANG GÕ trên màn hình; backend lưu nó trước rồi
   * mới chốt, để chốt đúng số người dùng đang thấy chứ không phải số đã lưu từ trước.
   */
  finalizeCostLines: (
    id: number,
    costIds: number[],
    importCosts?: PurchaseOrderImportCostPayload[],
  ) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/cost-lines/finalize`, {
      cost_ids: costIds,
      ...(importCosts ? { import_costs: importCosts } : {}),
    }),

  /**
   * bao-CR-453 — Mở lại một dòng đã quyết toán riêng lẻ (đặt `line_stage` về theo đơn).
   * Yêu cầu `purchase_order.approve` + lý do.
   */
  reopenCostLine: (id: number, costId: number, reason: string) =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/costs/${costId}/reopen`, { reason }),

  /** Tình trạng hồ sơ chứng từ — cập nhật được cả khi đơn đã hoàn thành. */
  setDocumentStatus: (id: number, documentStatus: string) =>
    apiPatch<PurchaseOrderDetail>(`${BASE_URL}/${id}/document-status`, {
      document_status: documentStatus,
    }),

  /**
   * Đổi tiến độ MỘT dòng. `status = '__resume__'` để tiếp tục sau khi Tạm ngưng;
   * Tạm ngưng / Hủy đơn bắt buộc có `reason`.
   */
  setItemProgress: (id: number, itemId: number, status: string, reason = '') =>
    apiPost<PurchaseOrderDetail>(`${BASE_URL}/${id}/items/${itemId}/progress`, {
      status,
      reason,
    }),
}
