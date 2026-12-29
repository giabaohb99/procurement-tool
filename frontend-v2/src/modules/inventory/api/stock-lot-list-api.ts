import { apiGet } from '@/core/api'
import type { LotDetail, LotListParams, LotListResult, LotMovesPage } from '../types/stock-lot-list'
import { mockListLots, mockLotDetail, mockLotMoves } from './stock-lot-list-mock'

/**
 * Nguồn dữ liệu của màn Lô hàng: `'mock'` đọc dữ liệu mẫu trong bộ nhớ, `'api'` gọi máy chủ. Máy chủ (Agent 5) đẩy ba đường
 * của mục 6 thì đổi sang `'api'` rồi xóa tệp mẫu.
 */
export const LOT_LIST_SOURCE: { current: 'mock' | 'api' } = { current: 'mock' }

const isMock = () => LOT_LIST_SOURCE.current === 'mock'

/** Ba đường của màn Lô hàng (plan 261229 mục 6). Quyền `stock.read`; lô ngoài phạm vi trả 404. */
export const stockLotListApi = {
  list: (params: LotListParams) =>
    isMock()
      ? mockListLots(params)
      : apiGet<LotListResult>('/api/stock/lot-list', {
          params: { ...params, include_empty: params.include_empty ? 1 : undefined },
        }),
  detail: (id: number) => (isMock() ? mockLotDetail(id) : apiGet<LotDetail>(`/api/stock/lots/${id}/detail`)),
  moves: (id: number, page: number, pageSize: number) =>
    isMock()
      ? mockLotMoves(id, page, pageSize)
      : apiGet<LotMovesPage>(`/api/stock/lots/${id}/moves`, { params: { page, page_size: pageSize } }),
}
