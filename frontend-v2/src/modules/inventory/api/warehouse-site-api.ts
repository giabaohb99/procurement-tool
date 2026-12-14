import { apiDelete, apiGet, apiPatch, apiPost } from '@/core/api'
import type { ListParams } from '@/shared/types/api'
import type {
  QcDonePayload,
  SiteCreatePayload,
  SiteMatrixResult,
  SiteUpdatePayload,
  SubCreatePayload,
  SubUpdatePayload,
  SubWarehouse,
  WarehouseSite,
  WarehouseTree,
} from '../types/warehouse-site'

/**
 * Đường API của mô hình kho ba cấp (bao-CR-810, hợp đồng mục 3.2 tệp `phase-01-chia-viec-va-api.md`; dạng vào / ra theo
 * `backend/app/modules/stock/warehouse_schema.py`): danh mục kho dạng cây, tạo / sửa kho vật lý, thêm / sửa / xóa kho con, bảng
 * tồn của một kho vật lý.
 */
const BASE = '/api/stock'

export const warehouseSiteApi = {
  getTree: () => apiGet<WarehouseTree>(`${BASE}/warehouse-tree`),
  /** Tạo kho vật lý; máy chủ tạo sẵn kho con theo mẫu của loại địa điểm. */
  createSite: (payload: SiteCreatePayload) => apiPost<WarehouseSite>(`${BASE}/sites`, payload),
  updateSite: (id: number, payload: SiteUpdatePayload) => apiPatch<WarehouseSite>(`${BASE}/sites/${id}`, payload),
  createSub: (siteId: number, payload: SubCreatePayload) =>
    apiPost<SubWarehouse>(`${BASE}/sites/${siteId}/subs`, payload),
  updateSub: (id: number, payload: SubUpdatePayload) => apiPatch<SubWarehouse>(`${BASE}/subs/${id}`, payload),
  deleteSub: (id: number) => apiDelete<null>(`${BASE}/subs/${id}`),
  /** Bảng tồn: không `sub_id` thì mỗi mã một dòng, số theo từng kho con; có `sub_id` thì tồn riêng kho con đó. */
  getSiteMatrix: <Row>(siteId: number, params: ListParams) =>
    apiGet<SiteMatrixResult<Row>>(`${BASE}/sites/${siteId}/matrix`, { params }),
  /**
   * *Kiểm xong* một mã ở kho con Chờ kiểm: gửi số đạt và số không đạt, máy chủ tách phiếu (plan 0.3 mục 4.3, 4.5).
   * Đường này CHƯA có trong hợp đồng mục 3.2 — tên đề xuất, chờ Agent 2 chốt.
   */
  completeQc: (subId: number, payload: QcDonePayload) => apiPost<unknown>(`${BASE}/subs/${subId}/qc-done`, payload),
}
