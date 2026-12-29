import { apiGet } from '@/core/api'
import type { LotDetail, LotListParams, LotListResult, LotMovesPage, LotMovesQuery } from '../types/stock-lot-list'
import { mockListLots, mockLotDetail, mockLotMoves } from './stock-lot-list-mock'

/**
 * Nguồn dữ liệu của màn Lô hàng: `'api'` gọi máy chủ (ba đường của Agent 5, 6652691ed), `'mock'` đọc dữ liệu mẫu trong bộ nhớ.
 * Bài kiểm màn tự đặt về `'mock'` ở đầu tệp vì không có máy chủ.
 */
export const LOT_LIST_SOURCE: { current: 'mock' | 'api' } = { current: 'api' }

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
  moves: (id: number, page: number, pageSize: number, query: LotMovesQuery = {}) =>
    isMock()
      ? mockLotMoves(id, page, pageSize, query)
      : apiGet<LotMovesPage>(`/api/stock/lots/${id}/moves`, { params: { page, page_size: pageSize, ...query } }),
}
