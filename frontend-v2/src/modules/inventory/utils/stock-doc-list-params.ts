import { STOCK_DOC_STATUS_CODE, TRANSIT_STATE_CODE } from '@/shared/constants/statuses'
import type { ListParams } from '@/shared/types/api'

/** Giá trị ô trạng thái mặc định: nháp và đã xác nhận (mục 4 tệp 05: phiếu đã hủy chỉ hiện khi chọn riêng). */
export const OPEN_STATUSES = 'open'
/** Ô trạng thái chọn *mọi trạng thái* — khác mặc định nên phải có giá trị riêng trên đường dẫn. */
export const STATUS_ALL = 'any'
/**
 * Thẻ *Đang vận chuyển* (phase-02 mục 3.4, 6): phiếu gửi đã xác nhận, kho đến chưa nhận đủ. Trạng thái TÍNH RA ở máy chủ
 * (`transit_state`), không phải mã `status` lưu.
 */
export const STATUS_IN_TRANSIT = 'transit'

export interface StockDocListFilters {
  docType: string
  status: string
  reasonId: string
  warehouseId: string
  companyId: string
  /** Nhà cung cấp, nơi gia công. */
  partnerId?: string
  /** Người lập: id TÀI KHOẢN. */
  createdBy?: string
  /**
   * Kiểu phiếu chuyển (D15). Không gửi thì máy chủ ẩn phiếu *ghi nhận nội bộ*; muốn xem thì gửi `1`. Chỉ có nghĩa khi đang lọc
   * loại phiếu chuyển, nơi gọi tự bỏ khi loại phiếu khác.
   */
  transferKind?: string
  /** Kho vật lý đến của phiếu gửi (phase-02 mục 6, `dest_site_id`): điều phối xem các chuyến về một kho. */
  destSiteId?: string
  dateFrom: string
  dateTo: string
  q: string
  /**
   * Lọc *Chưa có số hóa đơn* (đối chiếu vòng 2 mục B5): máy chủ chỉ trả phiếu nhập mua đã xác nhận còn trống Số hóa đơn.
   */
  noInvoice?: boolean
}

/**
 * Bộ lọc trên đường dẫn thành tham số gọi `GET /api/stock/docs`.
 *
 * - `all` (mốc *tất cả* của ô chọn) thì không gửi; `0` là giá trị thật nên vẫn gửi.
 * - Trạng thái mặc định gửi `status__in=1,2` (toán tử `in` của `apply_filters`); `any` không gửi gì.
 * - Giá trị không phải số ở ô id (đường dẫn bị sửa tay) thì bỏ, không gửi lên để ăn 400.
 */
export function buildStockDocListParams(filters: StockDocListFilters, allValue: string): ListParams {
  const params: ListParams = {}
  const putId = (key: string, raw: string) => {
    if (raw === allValue || raw === '' || !/^\d+$/.test(raw)) return
    params[key] = Number(raw)
  }
  putId('doc_type', filters.docType)
  putId('reason_id', filters.reasonId)
  putId('warehouse_id', filters.warehouseId)
  putId('company_id', filters.companyId)
  putId('partner_id', filters.partnerId ?? allValue)
  putId('created_by', filters.createdBy ?? allValue)
  putId('transfer_kind', filters.transferKind ?? allValue)
  putId('dest_site_id', filters.destSiteId ?? allValue)
  if (filters.status === OPEN_STATUSES) {
    params.status__in = `${STOCK_DOC_STATUS_CODE.DRAFT},${STOCK_DOC_STATUS_CODE.POSTED}`
  } else if (filters.status === STATUS_IN_TRANSIT) {
    params.transit_state = TRANSIT_STATE_CODE.IN_TRANSIT
  } else if (filters.status !== STATUS_ALL) {
    putId('status', filters.status)
  }
  if (filters.dateFrom) params.date_from = filters.dateFrom
  if (filters.dateTo) params.date_to = filters.dateTo
  if (filters.noInvoice) params.no_invoice = 1
  const keyword = filters.q.trim()
  if (keyword) params.q = keyword
  return params
}
