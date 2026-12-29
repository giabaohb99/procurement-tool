import { apiGet, apiPost, apiPut, downloadFile } from '@/core/api'
import { approvalApi } from '@/modules/approval/api/approval-api'
import type { ApprovalPreviewResult } from '@/modules/document/types/approval-preview'
import type { PaginatedResult } from '@/shared/types/api'
import type {
  ProductionRequestDetail,
  ProductionRequestInput,
  ProductionRequestList,
  ProductionRequestListParams,
  RequestLinkedOrders,
  RequestOption,
  RequestProductOption,
  RequestReceipts,
} from '../types/production-request'
import type { CopyResult, IdCode } from '../types/common'
import { isMock } from './data-source'
import * as mock from './production-request-mock'

const URL = '/api/production-requests'
/** Loại mã *Thành phẩm* (`ItemRole.FINISHED` ở máy chủ). */
const FINISHED_ITEM_ROLE = 4

/** `company` cho ô lọc; `own_company` cho trang lập và sửa, chỉ gồm công ty trong phạm vi người lập (plan điều 42). */
export type RequestOptionKind = 'company' | 'own_company' | 'brand' | 'processor' | 'requester'

const OPTION_SOURCE: Record<RequestOptionKind, { url: string; params?: Record<string, unknown> }> =
  {
    company: { url: '/api/companies', params: { is_active: true } },
    own_company: { url: `${URL}/meta/companies` },
    brand: { url: '/api/product-brands' },
    processor: { url: '/api/suppliers', params: { is_processor: true, is_active: true } },
    //  Danh mục nhân sự trả 403 với vai Kinh doanh, nên lấy đúng những người đã lập yêu cầu.
    requester: { url: `${URL}/meta/requesters` },
  }

export interface RequestDecision {
  id: number
  kind: 'approve' | 'return'
  text: string
  /** Phiên của Luồng phê duyệt; dữ liệu mẫu không có phiên. */
  instanceId?: number
}

/** Máy chủ trả phần trăm dạng chuỗi (`"33.33"`); màn hiện số tròn. */
function readPercent<T extends { received_pct: number | null }>(row: T): T {
  return {
    ...row,
    received_pct: row.received_pct === null ? null : Math.round(Number(row.received_pct)),
  }
}

/** Yêu cầu sản xuất, `hop-dong-api.md` mục 5. */
export const productionRequestApi = {
  list: (params: ProductionRequestListParams) =>
    isMock('request')
      ? mock.listRequests(params)
      : apiGet<ProductionRequestList>(URL, { params }).then((page) => ({
          ...page,
          items: page.items.map(readPercent),
        })),

  /** Có `ids` thì tệp chỉ gồm các yêu cầu đã chọn, không thì theo bộ lọc. */
  export: (params: ProductionRequestListParams, ids: number[] = []) =>
    isMock('request')
      ? mock.exportRequests()
      : downloadFile(`${URL}/export`, 'yeu-cau-san-xuat.xlsx', {
          ...params,
          ...(ids.length > 0 && { ids: ids.join(',') }),
        }),

  detail: (id: number) =>
    isMock('request')
      ? mock.getRequest(id)
      : apiGet<ProductionRequestDetail>(`${URL}/${id}`).then(readPercent),

  orders: (id: number) =>
    isMock('request')
      ? mock.getRequestOrders(id)
      : apiGet<RequestLinkedOrders>(`${URL}/${id}/orders`),

  receipts: (id: number) =>
    isMock('request')
      ? mock.getRequestReceipts(id)
      : apiGet<RequestReceipts>(`${URL}/${id}/receipts`),

  save: (id: number | null, input: ProductionRequestInput) => {
    if (isMock('request')) return mock.saveRequest(id, input)
    return id === null
      ? apiPost<ProductionRequestDetail>(URL, input)
      : apiPut<ProductionRequestDetail>(`${URL}/${id}`, input)
  },

  /** Nhân bản thành yêu cầu nháp mới (plan điều 58, hợp đồng 8.5). */
  copy: async (id: number): Promise<CopyResult> => {
    const created = isMock('request')
      ? await mock.copyRequest(id)
      : await apiPost<IdCode>(`${URL}/${id}/copy`, {})
    return { ...created, message: `Đã nhân bản thành yêu cầu nháp ${created.code}` }
  },

  /** Trả lại để sửa khi đã duyệt mà chưa lên đơn (plan điều 71, hợp đồng 5.6); lý do bắt buộc, trả cả gói chi tiết. */
  returnApproved: (id: number, reason: string) =>
    isMock('request')
      ? mock.returnApprovedRequest(id, reason)
      : apiPost<ProductionRequestDetail>(`${URL}/${id}/return-approved`, { reason }).then(
          readPercent,
        ),

  /**
   * Gợi ý mã bảng định mức cho ô Mã BDM BTP (plan điều 61, L07). Đường lỗi hay máy chủ cũ chưa có thì trả `null`: ô vẫn gõ
   * tay được, chỉ không gợi ý và không nhắc mã lạ.
   */
  bomLookup: async (
    q: string,
    productId?: number | null,
  ): Promise<{ value: string; label: string }[] | null> => {
    if (isMock('request')) return mock.lookupBoms(q, productId ?? undefined)
    try {
      return await apiGet<{ value: string; label: string }[]>(`${URL}/meta/bom-lookup`, {
        params: { q: q || undefined, product_id: productId || undefined },
      })
    } catch {
      return null
    }
  },

  submit: (id: number) =>
    isMock('request')
      ? mock.submitRequest(id)
      : apiPost<ProductionRequestDetail>(`${URL}/${id}/submit`, {}),

  cancel: (id: number, reason: string) =>
    isMock('request')
      ? mock.cancelRequest(id, reason)
      : apiPost<unknown>(`${URL}/${id}/cancel`, { reason }),

  /** Duyệt và trả lại đi qua Luồng phê duyệt chung, không có đường riêng của yêu cầu. */
  decide: ({ id, kind, text, instanceId = 0 }: RequestDecision): Promise<unknown> => {
    if (isMock('request')) return mock.decideRequest(id, kind, text)
    return kind === 'approve'
      ? approvalApi.approve(instanceId, text)
      : approvalApi.return(instanceId, text)
  },

  /** Tên người hoặc nhóm sẽ duyệt, cho ô *Người duyệt* trước khi gửi. */
  approverPreview: async (companyId: number): Promise<{ name: string }> => {
    if (isMock('request')) return mock.previewApprover()
    const flow = await apiGet<ApprovalPreviewResult>(`${URL}/meta/approver-preview`, {
      params: { company_id: companyId },
    })
    if (flow.mode !== 'flow') return { name: 'Chưa khai luồng duyệt' }
    const names = flow.steps.map(
      (step) =>
        step.approvers.map((person) => person.name).join(' hoặc ') ||
        step.unresolved_reason ||
        step.name,
    )
    return { name: names.join(', rồi ') }
  },

  /** `requestId` chỉ có nghĩa với `own_company` ở trang sửa: máy chủ xét quyền sửa đúng yêu cầu đó thay cho quyền lập. */
  options: async (kind: RequestOptionKind, requestId?: number): Promise<RequestOption[]> => {
    if (isMock('request')) return mock.listOptions(kind)
    const { url, params } = OPTION_SOURCE[kind]
    //  Danh mục thì phân trang, còn `meta/requesters` trả thẳng một mảng.
    const data = await apiGet<PaginatedResult<RequestOption> | RequestOption[]>(url, {
      params: { page: 1, page_size: 500, ...params, ...(requestId && { request_id: requestId }) },
    })
    const rows = Array.isArray(data) ? data : data.items
    return rows.map(({ id, code, name }) => ({ id, code, name }))
  },

  products: async (keyword: string): Promise<RequestProductOption[]> => {
    if (isMock('request')) return mock.searchProducts(keyword)
    //  Không gửi `item_role` thì máy chủ chỉ trả mã của Thu mua (bao bì, nguyên liệu), không có thành phẩm.
    const rows = await apiGet<{ items: ProductRow[] }>('/api/products', {
      params: {
        page: 1,
        page_size: 30,
        search: keyword,
        is_active: true,
        with_total: false,
        item_role: FINISHED_ITEM_ROLE,
      },
    })
    const packSizes = await suggestPackSizes(rows.items.map((row) => row.id))
    return rows.items.map((row) => ({
      id: row.id,
      code: row.code,
      name: row.name,
      legal_name: row.legal_name ?? '',
      category_name: row.item_group ?? '',
      unit_name: row.unit ?? '',
      pack_size: packSizes.get(row.id) ?? 0,
    }))
  },
}

/**
 * Quy cách thùng gần nhất của từng mã theo phiếu kho, để điền sẵn khi chọn mã; mã chưa có thì 0. Chỉ là gợi ý nên
 * đường này lỗi vẫn phải chọn được mã.
 */
async function suggestPackSizes(productIds: number[]): Promise<Map<number, number>> {
  if (productIds.length === 0) return new Map()
  const rows = await apiGet<{ product_id: number; pack_size: number }[]>(`${URL}/meta/pack-sizes`, {
    params: { product_ids: productIds.join(',') },
  }).catch(() => [])
  return new Map(rows.map((row) => [row.product_id, row.pack_size]))
}

/** Dòng của đường tìm sản phẩm chung. */
interface ProductRow {
  id: number
  code: string
  name: string
  item_group?: string
  unit?: string
  legal_name?: string
}
