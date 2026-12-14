import { apiGet, apiPatch, apiPost, apiPut } from '@/core/api'
import { salesOrderApi } from '@/modules/customer/api/sales-order-api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import type { PlanningBoard } from '../types/outsource-order'
import type {
  CoordinatorOption,
  DispatchAssignment,
  MaterialPlan,
  MaterialPurchaseRequestInput,
  ProductionOrder,
  ProductionOrderLineBatch,
  ProductionOrderLinePatch,
  SupplierProductionProfile,
  SupplierProductionProfileInput,
} from '../types/production-order'

export const PRODUCTION_ORDER_API = '/api/production-orders'

/** Đơn sản xuất (hộp nhận đơn), bảng kiểm 7 nhóm, kế hoạch NVL, thông số NCC và bảng kế hoạch theo NCC. */
export const productionOrderApi = {
  list: (params: ListParams) => apiGet<PaginatedResult<ProductionOrder>>(PRODUCTION_ORDER_API, { params }),
  get: (id: number) => apiGet<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}`),
  updateLine: (id: number, lineId: number, body: ProductionOrderLinePatch) =>
    apiPatch<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/lines/${lineId}`, body),
  setCheck: (id: number, group: number, body: { status: number; note: string; data?: Record<string, unknown> | null }) =>
    apiPut<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/checks/${group}`, body),
  confirm: (id: number, supplierId: number) =>
    apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/confirm`, { supplier_id: supplierId }),
  reject: (id: number, reason: string) => apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/reject`, { reason }),
  cancel: (id: number, reason: string) => apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/cancel`, { reason }),
  setAllOrdersCreated: (id: number, value: boolean) =>
    apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/all-orders-created`, { value }),
  materials: (id: number) => apiGet<MaterialPlan>(`${PRODUCTION_ORDER_API}/${id}/materials`),
  createPurchaseRequest: (id: number, body: MaterialPurchaseRequestInput) =>
    apiPost<{ pr_id: number; pr_code: string }>(`${PRODUCTION_ORDER_API}/${id}/purchase-requests`, body),
  planning: (params: { from?: string; to?: string; supplier_id?: number }) =>
    apiGet<PlanningBoard>(`${PRODUCTION_ORDER_API}/planning`, { params }),
  supplierProfile: (supplierId: number) =>
    apiGet<SupplierProductionProfile>(`${PRODUCTION_ORDER_API}/supplier-profiles/${supplierId}`),
  saveSupplierProfile: (supplierId: number, body: SupplierProductionProfileInput) =>
    apiPut<{ supplier_id: number }>(`${PRODUCTION_ORDER_API}/supplier-profiles/${supplierId}`, body),

  //  Duyệt điều phối MỘT vòng (11/12/2026): Trưởng bộ phận sản xuất duyệt + giao chuyên viên điều phối theo dòng; Admin sản xuất
  //  duyệt thay được. Dòng không gửi giữ người máy chủ đã tự gán theo bảng phân công.
  coordinatorOptions: () => apiGet<CoordinatorOption[]>(`${PRODUCTION_ORDER_API}/coordinator-options`),
  approveDispatch: (id: number, note: string, assignments: DispatchAssignment[]) =>
    apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/dispatch/approve`, { note, assignments }),
  /** Yêu cầu chỉnh sửa: trả đơn về Kinh doanh. */
  returnForEdit: (id: number, reason: string) =>
    apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/dispatch/return`, { reason }),
  /** Hủy bỏ trên thanh duyệt điều phối = từ chối sản xuất kèm lý do. */
  rejectInDispatch: (id: number, reason: string) =>
    apiPost<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/dispatch/reject`, { reason }),
  /** Kinh doanh gửi lại đơn bị trả về (quyền `sales_order.write`). */
  resubmit: (id: number, note: string) =>
    apiPost<{ id: number; dispatch_status: number }>(`${PRODUCTION_ORDER_API}/${id}/dispatch/resubmit`, { note }),
  reassignCoordinators: (id: number, assignments: DispatchAssignment[]) =>
    apiPut<ProductionOrder>(`${PRODUCTION_ORDER_API}/${id}/dispatch/coordinators`, { assignments }),
  /**
   * Các lần sản xuất và nhận hàng của một dòng — sống trên dòng đơn CRM gốc nên đi đúng đường (và đúng bộ trường) của đơn hàng:
   * gửi CẢ BỘ kèm `id` và đủ cột (kho, vận chuyển, chi phí, hóa đơn, cam kết giao…). Thiếu id là máy chủ coi lần cũ bị xóa và lần
   * mới được thêm — mất phiếu giao đính kèm (11/12/2026). Quyền `production_order.write`, tổng nhận không quá tổng sẵn kho.
   */
  setLineBatches: (salesOrderId: number, salesOrderLineId: number, batches: ProductionOrderLineBatch[]) =>
    salesOrderApi.setLineBatches(salesOrderId, salesOrderLineId, batches),
}
