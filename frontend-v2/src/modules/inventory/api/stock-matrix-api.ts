import { apiGet } from '@/core/api'
import type { ListParams } from '@/shared/types/api'
import type {
  LookupItemRow,
  LookupMode,
  LookupResult,
  LookupSubRow,
  StockItemDetail,
  StockItemLotsPage,
  StockItemMovesPage,
  StockItemOrdersPage,
  StockItemParams,
  TotalMatrixExpand,
  TotalMatrixResult,
  TransitDoc,
} from '../types/stock-matrix'
import type { StockItemFlow, StockItemFlowParams } from '../types/stock-item-flow'

/**
 * Đường API của ba màn tồn (bao-CR-810 phần C), hợp đồng mục 3.2 tệp `phase-01-chia-viec-va-api.md`. Máy chủ (phần A) lọc,
 * xếp, phân trang và bỏ số tiền với người thiếu `stock_value.read`.
 */
const BASE = '/api/stock'

export const stockMatrixApi = {
  /** Màn 3: mỗi mã một dòng, mỗi kho vật lý một cột. */
  totalMatrix: (params: ListParams) => apiGet<TotalMatrixResult>(`${BASE}/total-matrix`, { params }),
  /**
   * Màn 3, mũi tên mở dòng: số theo kho con và phiếu đang chuyển của một mã + thương hiệu (dòng tồn tách theo thương hiệu).
   * Dòng hàng chưa có thương hiệu (`brandId` null) gửi `brand_id=0`: bỏ tham số thì máy chủ trả số của MỌI thương hiệu (lượt rà C1).
   */
  totalMatrixExpand: (productCode: string, brandId: number | null | undefined, companyId?: number) =>
    apiGet<TotalMatrixExpand>(`${BASE}/total-matrix/expand`, {
      params: { product_code: productCode, brand_id: brandId ?? 0, company_id: companyId },
    }),
  /** Màn 3, bảng *Đang vận chuyển*; `only_late` lọc phiếu quá `late_days` ngày. */
  transitDocs: (params: { late_days?: number; only_late?: boolean; company_id?: number; site_id?: number }) =>
    apiGet<{ items: TransitDoc[]; total?: number }>(`${BASE}/transit-docs`, {
      params: {
        late_days: params.late_days,
        only_late: params.only_late ? 1 : undefined,
        company_id: params.company_id,
        site_id: params.site_id,
      },
    }),
  /** Màn 8: tra cứu tồn, hai cách xem. */
  lookup: <M extends LookupMode>(mode: M, params: ListParams) =>
    apiGet<LookupResult<M extends 'item' ? LookupItemRow : LookupSubRow>>(`${BASE}/lookup`, {
      params: { ...params, mode },
    }),
  /** Màn 7: một mã tại một kho vật lý (`siteId`) hoặc Kho tổng (bỏ trống). */
  item: (productCode: string, params: StockItemParams) =>
    apiGet<StockItemDetail>(`${BASE}/items/${encodeURIComponent(productCode)}`, { params }),
  /** Màn 7, một trang bảng *Phiếu kho của mã này*, mới nhất trước. */
  itemMoves: (productCode: string, params: StockItemParams) =>
    apiGet<StockItemMovesPage>(`${BASE}/items/${encodeURIComponent(productCode)}/moves`, { params }),
  /** Màn 7, một trang bảng *Đơn mua hàng có mã này*; `date_from`, `date_to` là Ngày đặt. */
  itemOrders: (productCode: string, params: StockItemParams) =>
    apiGet<StockItemOrdersPage>(`${BASE}/items/${encodeURIComponent(productCode)}/purchase-orders`, { params }),
  /** Màn 7, một trang thẻ *Các lô của mã này*. */
  itemLots: (productCode: string, params: StockItemParams) =>
    apiGet<StockItemLotsPage>(`${BASE}/items/${encodeURIComponent(productCode)}/lots`, { params }),
  /** Màn 7, khối Hàng vào ra: nhập, xuất, tồn cuối theo tuần hoặc tháng (plan 261219 mục 3). */
  itemFlow: (productCode: string, params: StockItemFlowParams) =>
    apiGet<StockItemFlow>(`${BASE}/items/${encodeURIComponent(productCode)}/flow`, { params }),
}
