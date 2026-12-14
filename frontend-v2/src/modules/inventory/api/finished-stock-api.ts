import { apiGet, apiPatch, apiPost } from '@/core/api'
import type { ListParams } from '@/shared/types/api'

import type {
  FinishedLotDetail,
  FinishedLotInput,
  FinishedLotPatch,
  FinishedLotRow,
  FinishedStockSummary,
  StockPlan,
  StockPlanAllocation,
  StockPlanOptions,
  UnassignedStock,
} from '../types/finished-stock'

const LOTS = '/api/finished-lots'
const PLANS = '/api/stock-plans'

type Page<T> = { total: number; items: T[] }

/** Tồn thành phẩm theo lô (khóa `finished_lot`) và phương án dùng tồn kho cho đơn hàng (khóa `stock_plan`). */
export const finishedStockApi = {
  listLots: (params: ListParams) => apiGet<Page<FinishedLotRow>>(LOTS, { params }),
  listSummary: (params: ListParams) => apiGet<Page<FinishedStockSummary>>(`${LOTS}/summary`, { params }),
  pickOptions: () =>
    apiGet<{ company_id: number; companies: { id: number; code: string; name: string }[] }>(`${LOTS}/pick-options`),
  listUnassigned: () => apiGet<UnassignedStock[]>(`${LOTS}/unassigned`),
  getLot: (id: number) => apiGet<FinishedLotDetail>(`${LOTS}/${id}`),
  createLot: (body: FinishedLotInput) => apiPost<FinishedLotDetail>(LOTS, body),
  updateLot: (id: number, body: FinishedLotPatch) => apiPatch<FinishedLotDetail>(`${LOTS}/${id}`, body),
  listPlans: (params: ListParams) => apiGet<Page<StockPlan>>(PLANS, { params }),
  getPlan: (id: number) => apiGet<StockPlan>(`${PLANS}/${id}`),
  listPlanOptions: (id: number) => apiGet<StockPlanOptions>(`${PLANS}/${id}/pick-options`),
  approvePlan: (id: number, body: { note: string; allocations: StockPlanAllocation[] }) =>
    apiPost<StockPlan>(`${PLANS}/${id}/approve`, body),
  returnPlan: (id: number, reason: string) => apiPost<StockPlan>(`${PLANS}/${id}/return`, { reason }),
  transferPlan: (id: number) => apiPost<StockPlan>(`${PLANS}/${id}/transfer`),
  issuePlan: (id: number) => apiPost<StockPlan>(`${PLANS}/${id}/issue`),
}
