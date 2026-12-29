/**
 * Số seri (bao-CR-810, thiết kế 08 mục 3.6, 6; hợp đồng `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md`).
 * Seri chỉ cảnh báo, không chặn, không bắt khớp số lượng.
 */

/** `POST /api/stock/serials/parse`: tách chữ dán (xuống dòng, phẩy, chấm phẩy, tab, khoảng trắng; mẩu `A..B` là dải) hoặc dải số. */
export interface SerialParseInput {
  product_id?: number
  text?: string
  range_from?: string
  range_to?: string
}

export interface SerialParseItem {
  serial_no: string
  /** Trùng trong danh sách vừa gửi. */
  duplicate: boolean
  /** Tên kho / ngăn khi seri đang Trong kho và người gọi xem được; còn lại null. */
  location: string | null
  /** Trạng thái trong sổ seri (`StockSerialStatus`); null = chưa có trong sổ seri. */
  status: number | null
}

export interface SerialParseResult {
  serial_nos: string[]
  items: SerialParseItem[]
  /** Lỗi không chặn (dải quá dài, mẩu quá 80 ký tự): phần hợp lệ vẫn có trong `serial_nos`. */
  errors: string[]
}

/** Một dòng của `GET /api/stock/serials` (tra seri, hộp chọn seri khi xuất). */
export interface StockSerialRow {
  id: number
  serial_no: string
  product_id: number
  product_code: string
  product_name: string
  lot_id: number | null
  lot_no: string | null
  status: number
  status_label: string
  company_id: number | null
  warehouse_id: number | null
  warehouse_name: string | null
  /** Loại ngăn: ngăn Dùng được chỉ ghi tên kho vật lý. Máy chủ cũ chưa trả: vắng. */
  warehouse_kind?: number | null
  site_name: string | null
  last_doc_id: number | null
  last_doc_code: string | null
  last_doc_date: string | null
  last_partner_name: string | null
}

export interface StockSerialListParams {
  q?: string
  product_id?: number
  company_id?: number
  /** Kho vật lý hay Kho tổng: gồm mọi kho bên dưới. */
  warehouse_id?: number
  /** 0 = hàng chưa có thương hiệu. */
  brand_id?: number | null
  condition?: number
  /** 0 = hàng không lô. */
  lot_id?: number | null
  owner_type?: number
  owner_id?: number
  /** Vắng: mọi trạng thái trừ *Chưa nhập*. */
  status?: number
  page?: number
  page_size?: number
  /** Ngày của lần đi gần nhất, tính cả hai đầu (plan 261229 mục 5.3). */
  date_from?: string
  date_to?: string
  /** `serial_no`, `lot_no`, `last_date`; dấu trừ là giảm. */
  sort?: string
}

/** Một phiếu đã xác nhận có seri (`GET /api/stock/serials/{id}/history`), mới nhất trước. */
export interface StockSerialHistoryEntry {
  doc_id: number
  doc_code: string
  doc_type: number
  doc_date: string
  line_id: number
  from_warehouse_name: string | null
  to_warehouse_name: string | null
  partner_name: string | null
  created_by_name: string | null
  /** Mục này là phiếu hủy (phiếu đảo). */
  is_reversal: boolean
  /** Phiếu gốc này đã bị hủy. */
  cancelled: boolean
  /**
   * Phiếu nằm trong phạm vi `stock_doc.read` của người xem (S4 biên bản rà). `false` thì màn không để link
   * (mở ra trang không có quyền); vắng (máy chủ cũ) coi như có.
   */
  in_scope?: boolean
}

export interface StockSerialHistory {
  serial: StockSerialRow
  items: StockSerialHistoryEntry[]
}
