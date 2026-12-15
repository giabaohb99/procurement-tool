import { apiGet, apiPost, apiPut, downloadFile } from '@/core/api'
import type {
  BomDetail,
  BomExplodeRequest,
  BomExplodeResult,
  BomListParams,
  BomLinePayload,
  BomListResult,
} from '../types/bom'

const BASE_URL = '/api/boms'

/**
 * Thao tác ghi / bung tự báo lỗi bằng toast của màn (cần dịch 409), nên tắt toast tự động của `httpClient`
 * để một lỗi không hiện hai lần (rà mã CR-817).
 */
const SILENT = { _silent: true } as never

/** Tầng API định mức: chỉ gọi HTTP. Đường ghi vòng đời trả chi tiết bản kèm `warnings`. */
export const bomApi = {
  list: (params: BomListParams = {}) =>
    apiGet<BomListResult>(BASE_URL, { params }),

  getById: (id: number) => apiGet<BomDetail>(`${BASE_URL}/${id}`),

  activate: (id: number) => apiPost<BomDetail>(`${BASE_URL}/${id}/activate`, undefined, SILENT),

  setDefault: (id: number) => apiPost<BomDetail>(`${BASE_URL}/${id}/set-default`, undefined, SILENT),

  /**
   * Lưu CẢ BỘ dòng của bản nháp / chờ duyệt (dòng vắng mặt bị xóa). `expectedSignature` = `lines_signature` lúc mở bản: dòng đã bị
   * người khác sửa từ đó thì máy chủ trả 409 câu mở đầu *Nháp này vừa được…* (xem `utils/bom-stale-draft.ts`).
   */
  saveLines: (id: number, items: BomLinePayload[], expectedSignature?: string) =>
    apiPut<BomDetail>(
      `${BASE_URL}/${id}/lines`,
      { items, ...(expectedSignature ? { expected_signature: expectedSignature } : {}) },
      SILENT,
    ),

  /** Cho hết hiệu lực: ghi chú lý do bắt buộc 1 đến 500 ký tự. */
  retire: (id: number, note: string) => apiPost<BomDetail>(`${BASE_URL}/${id}/retire`, { note }, SILENT),

  /** Đường bung có ghi nhật ký xem công thức nên là POST: chỉ gọi khi người dùng bấm, không tải lúc mở màn. */
  explode: (id: number, body: BomExplodeRequest) =>
    apiPost<BomExplodeResult>(`${BASE_URL}/${id}/explode`, body, SILENT),

  /** Xuất Excel một bản. `qty` chỉ gửi khi `levels = 'all'`. Tên tệp thật do backend đặt; tên này chỉ là dự phòng. */
  exportFile: (bom: { id: number; code: string }, opts: { levels: '1' | 'all'; qty?: number | string }) =>
    downloadFile(`${BASE_URL}/${bom.id}/export`, `dinh-muc-${bom.code}.xlsx`, {
      levels: opts.levels,
      ...(opts.levels === 'all' && opts.qty !== undefined ? { qty: opts.qty } : {}),
    }),
}
