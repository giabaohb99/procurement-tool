import { httpClient, apiDelete, apiGet, apiPatch, apiPost, apiPut, downloadFile } from '@/core/api'
import type {
  BomDetail,
  BomExplodeRequest,
  BomExplodeResult,
  BomCreatePayload,
  BomHeaderPatch,
  BomReviseResult,
  BomListParams,
  BomLinePayload,
  BomListResult,
} from '../types/bom'
import type { BomLabelCheck } from '../types/bom-label-check'
import type { BomPrintData, BomPrintLevels } from '../types/bom-print'
import type { BomWhereUsedParams, BomWhereUsedResult } from '../types/bom-where-used'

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

  /** Các bản của mã thiếu nhãn hoặc nhãn khác tên. */
  checkLabels: (productId: number) => apiGet<BomLabelCheck>(`/api/products/${productId}/bom-label-check`),

  /** Đổi thẳng mã nhãn của bản đang hiệu lực, chưa sản xuất lần nào; `line_id` trống là thêm dòng Nhãn. */
  fixLabels: (id: number, items: { line_id: number | null; component_id: number }[]) => apiPut<BomDetail>(`${BASE_URL}/${id}/labels`, { items }, SILENT),

  /** Tra ngược một tầng (B06): mã này nằm trong những bản nào. Ghi dấu *xem công thức* nên chỉ gọi khi người dùng mở tab. */
  whereUsed: (params: BomWhereUsedParams) => apiGet<BomWhereUsedResult>(`${BASE_URL}/where-used`, { params }),

  /** Lập bản NHÁP mới hẳn cho một mã (201). */
  create: (payload: BomCreatePayload) => apiPost<BomDetail>(BASE_URL, payload, SILENT),

  /** Sửa đầu phiếu: chỉ gửi ô đổi. Người sau thắng từng ô (không kiểm chữ ký). */
  updateHeader: (id: number, patch: BomHeaderPatch) => apiPatch<BomDetail>(`${BASE_URL}/${id}`, patch, SILENT),

  /** Xóa bản NHÁP (dòng đi theo). */
  remove: (id: number) => apiDelete<null>(`${BASE_URL}/${id}`, SILENT),

  /** Lập bản thay NHÁP từ bản hiệu lực; đã có bản thay đang mở thì trả bản đó (200, `message` khác 201). */
  revise: async (id: number): Promise<BomReviseResult> => {
    const res = await httpClient.post(`${BASE_URL}/${id}/revise`, undefined, SILENT)
    return { bom: res.data.data as BomDetail, created: res.status === 201, message: String(res.data.message ?? '') }
  },

  /** Nhân bản một bản ở mọi trạng thái thành bản NHÁP mới của cùng mã, không thay cho bản nào. */
  duplicate: (id: number) => apiPost<BomDetail>(`${BASE_URL}/${id}/duplicate`, undefined, SILENT),

  activate: (id: number) => apiPost<BomDetail>(`${BASE_URL}/${id}/activate`, undefined, SILENT),

  setDefault: (id: number) => apiPost<BomDetail>(`${BASE_URL}/${id}/set-default`, undefined, SILENT),

  /**
   * Lưu CẢ BỘ dòng của bản nháp (dòng vắng mặt bị xóa). `expectedSignature` = `lines_signature` lúc mở bản: dòng đã bị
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

  /** Dữ liệu phiếu in (B04). Ghi nhật ký `print` và dấu *xem công thức* nên chỉ gọi từ trang in. `qty` chỉ gửi khi `levels = 'all'`. */
  print: (id: number, opts: { levels: BomPrintLevels; qty?: string }) =>
    apiGet<BomPrintData>(`${BASE_URL}/${id}/print`, { params: { levels: opts.levels, ...(opts.levels === 'all' && opts.qty ? { qty: opts.qty } : {}) } }),

  /** Xuất Excel một bản. Có `qty` là xuất từ phần *Tính vật tư*: nhân theo số đó, cộng cả số làm thêm. Tên tệp thật do backend đặt; tên này chỉ là dự phòng. */
  exportFile: (bom: { id: number; code: string }, opts: { levels: '1' | 'all'; qty?: number | string }) =>
    downloadFile(`${BASE_URL}/${bom.id}/export`, `dinh-muc-${bom.code}.xlsx`, {
      levels: opts.levels,
      ...(opts.qty !== undefined ? { qty: opts.qty, with_waste: true } : {}),
    }),
}
