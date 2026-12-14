import { apiDelete, apiGet, apiPost, apiPut } from '@/core/api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import type {
  CoordinatorAssignmentInput,
  CoordinatorAssignmentList,
  ProductionBatchRow,
  ProductionProgressRow,
  StockInDetail,
  StockInRow,
} from '../types/production-board'

export const PRODUCTION_BOARD_API = '/api/production'

/**
 * Ba bảng theo dõi của Điều phối sản xuất (đọc bằng `production_order.read`, phạm vi theo đơn sản xuất) và bảng phân công chuyên
 * viên điều phối theo NCC (`production_dispatch.read`; sửa bằng `approve` hoặc `write`). Ghi các lần sản xuất / nhận hàng đi
 * đường của đơn hàng (`salesOrderApi.setLineBatches`), không có ở đây.
 */
export const productionBoardApi = {
  progress: (params: ListParams) => apiGet<PaginatedResult<ProductionProgressRow>>(`${PRODUCTION_BOARD_API}/progress`, { params }),
  batches: (params: ListParams) => apiGet<PaginatedResult<ProductionBatchRow>>(`${PRODUCTION_BOARD_API}/batches`, { params }),
  stockIn: (params: ListParams) => apiGet<PaginatedResult<StockInRow>>(`${PRODUCTION_BOARD_API}/stock-in`, { params }),
  stockInLine: (lineId: number) => apiGet<StockInDetail>(`${PRODUCTION_BOARD_API}/stock-in/${lineId}`),
  assignments: () => apiGet<CoordinatorAssignmentList>(`${PRODUCTION_BOARD_API}/coordinator-assignments`),
  saveAssignment: (supplierId: number, body: CoordinatorAssignmentInput) =>
    apiPut<{ id: number }>(`${PRODUCTION_BOARD_API}/coordinator-assignments/${supplierId}`, body),
  deleteAssignment: (supplierId: number) => apiDelete<null>(`${PRODUCTION_BOARD_API}/coordinator-assignments/${supplierId}`),
  autoAssign: () => apiPost<{ created: string[] }>(`${PRODUCTION_BOARD_API}/coordinator-assignments/auto`),
}
