/**
 * duoc-CR-784 — gọi API cụm Giá bao bì.
 *
 * Tác động giá + Bảng giá ở `/api/packaging-cost` (phase 04); báo giá, ngưỡng, định mức là ba router
 * CRUD riêng (phase 03) — báo giá và định mức đi qua lớp `shared/crud`, ở đây chỉ còn ngưỡng (một
 * dòng mỗi mã, tra theo `product_code`).
 */
import { apiGet, apiPost, downloadFile, httpClient } from '@/core/api'
import { filenameFromContentDisposition } from '@/core/api/download-file'

import { readBlobErrorMessage } from './customs-api'
import type {
  PackagingBomSource,
  PackagingCodeOptionScope,
  PackagingCodeOption,
  PackagingFgOption,
  PackagingHistoryParams,
  PackagingHistoryResult,
  PackagingImpactRequest,
  PackagingImpactResult,
  PackagingLastPricesParams,
  PackagingLastPricesResult,
  PackagingMaterialHistoryParams,
  PackagingMaterialPriceListParams,
  PackagingOverviewParams,
  PackagingOverviewResult,
  PackagingPriceListParams,
  PackagingPriceListResult,
} from '../types/packaging-cost-types'

const BASE = '/api/packaging-cost'
export const PACKAGING_QUOTE_API = '/api/product-price-quotes'
export const PACKAGING_BOM_API = '/api/packaging-boms'

/**
 * Danh sách mã cho ô chọn nhiều — nạp một lần, lọc ở trình duyệt. `bom` (mặc định, màn Tác động) = mã đang dùng trong định
 * mức (~1.500); `all` = mọi mã có trong sổ giá (Giá mua gần nhất, Bảng giá, Lịch sử mua hàng). Mỗi mã kèm tên NCC từng bán.
 */
export async function fetchPackagingCodeOptions(
  scope: PackagingCodeOptionScope = 'bom',
): Promise<PackagingCodeOption[]> {
  //  Hợp đồng chỉ nói "trả đủ" — nhận cả mảng trần lẫn khuôn `{items}` của danh sách cho chắc.
  const res = await apiGet<PackagingCodeOption[] | { items: PackagingCodeOption[] }>(
    `${BASE}/code-options`,
    scope === 'all' ? { params: { scope } } : undefined,
  )
  return Array.isArray(res) ? res : (res.items ?? [])
}

/** Tính tác động — đọc thuần, không ghi nhật ký nên được gọi bằng `useQuery`. */
export function fetchPackagingImpact(body: PackagingImpactRequest) {
  return apiPost<PackagingImpactResult>(`${BASE}/impact`, body)
}

export function fetchPackagingPriceList(params: PackagingPriceListParams) {
  return apiGet<PackagingPriceListResult>(`${BASE}/price-list`, { params })
}

/** Xuất Bảng giá — cùng bộ lọc + thứ tự đang xem, không kèm `page`. */
export async function exportPackagingPriceList(params: PackagingPriceListParams) {
  try {
    await downloadFile(`${BASE}/price-list/export`, 'bang-gia-vtbb.xlsx', { ...params })
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}

/**
 * bao-CR-800 — Bảng giá nguyên liệu (sản phẩm nhóm `NL`): ba đường RIÊNG, gác bằng khóa `packaging_material_price`. Người chỉ
 * giữ khóa này gọi `price-list` / `code-options` của VTBB là 403, nên màn nguyên liệu chỉ được gọi ba hàm dưới đây.
 */
export function fetchPackagingMaterialPriceList(params: PackagingMaterialPriceListParams) {
  return apiGet<PackagingPriceListResult>(`${BASE}/material-price-list`, { params })
}

/** Xuất Bảng giá nguyên liệu — cùng bộ lọc + thứ tự đang xem, không kèm `page`. */
export async function exportPackagingMaterialPriceList(params: PackagingMaterialPriceListParams) {
  try {
    await downloadFile(`${BASE}/material-price-list/export`, 'bang-gia-nguyen-lieu.xlsx', { ...params })
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}

/** Danh sách mã cho ô chọn mã của Bảng giá nguyên liệu: mọi mã nguyên liệu đã có giá, kèm tên NCC từng bán. */
export async function fetchPackagingMaterialCodeOptions(): Promise<PackagingCodeOption[]> {
  const res = await apiGet<{ items: PackagingCodeOption[] }>(`${BASE}/material-code-options`)
  return res.items ?? []
}

export function fetchPackagingLastPrices(params: PackagingLastPricesParams) {
  return apiGet<PackagingLastPricesResult>(`${BASE}/last-prices`, { params })
}

/** Xuất Giá mua gần nhất — cùng bộ lọc, số lần `n` + thứ tự đang xem, không kèm `page`. */
export async function exportPackagingLastPrices(params: PackagingLastPricesParams) {
  try {
    await downloadFile(`${BASE}/last-prices/export`, 'gia-mua-gan-nhat.xlsx', { ...params })
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}

/** Tổng hợp theo sản phẩm: mọi sản phẩm có định mức, chi phí / chai cũ so với mới + xu hướng; lọc / xếp / trang tại máy chủ. */
export function fetchPackagingProductOverview(params: PackagingOverviewParams) {
  return apiGet<PackagingOverviewResult>(`${BASE}/product-overview`, { params })
}

/** Xuất Tổng hợp theo sản phẩm — cùng bộ lọc + thứ tự đang xem, không kèm `page`. */
export async function exportPackagingProductOverview(params: PackagingOverviewParams) {
  try {
    await downloadFile(`${BASE}/product-overview/export`, 'tong-hop-theo-san-pham.xlsx', { ...params })
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}

/** Lịch sử mua hàng: từng lần mua + KPI + biểu đồ; lọc / xếp / phân trang tại máy chủ. */
export function fetchPackagingHistory(params: PackagingHistoryParams) {
  return apiGet<PackagingHistoryResult>(`${BASE}/history`, { params })
}

/** Xuất Lịch sử mua hàng — cùng bộ lọc + thứ tự đang xem, không kèm `page`. */
export async function exportPackagingHistory(params: PackagingHistoryParams) {
  try {
    await downloadFile(`${BASE}/history/export`, 'lich-su-mua-hang.xlsx', { ...params })
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}

/**
 * bao-CR-801 — Lịch sử mua nguyên liệu: hai đường RIÊNG, gác bằng khóa `packaging_material_price` (cùng khuôn kết quả với
 * `GET /history` chế độ mã). Đường `history` của VTBB không trả mã nguyên liệu, và người chỉ giữ khóa nguyên liệu gọi nó là 403.
 */
export function fetchPackagingMaterialHistory(params: PackagingMaterialHistoryParams) {
  return apiGet<PackagingHistoryResult>(`${BASE}/material-history`, { params })
}

/** Xuất Lịch sử mua nguyên liệu — cùng bộ lọc + thứ tự đang xem, không kèm `page`. */
export async function exportPackagingMaterialHistory(params: PackagingMaterialHistoryParams) {
  try {
    await downloadFile(`${BASE}/material-history/export`, 'lich-su-mua-nguyen-lieu.xlsx', { ...params })
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}

/** duoc-CR-825 — nguồn định mức của cụm: `shared` = công tắc bật, `uncovered` = số mã bảng cũ chưa phủ (0 khi tắt). */
export async function fetchPackagingBomSource(): Promise<PackagingBomSource> {
  return apiGet<PackagingBomSource>(`${BASE}/bom-source`)
}

/** Sản phẩm (mã HH) có định mức bao bì — nạp một lần cho ô chọn của chế độ "Theo mã sản phẩm". */
export async function fetchPackagingFgOptions(): Promise<PackagingFgOption[]> {
  const res = await apiGet<{ items: PackagingFgOption[] }>(`${BASE}/fg-options`)
  return res.items ?? []
}

/**
 * Xuất màn Tác động (2 sheet). Đường là POST (thân giống `/impact`) nên không dùng được
 * `downloadFile` (chỉ GET) — tự tải blob rồi bấm hộ một thẻ `<a>`.
 */
export async function exportPackagingImpact(body: PackagingImpactRequest) {
  try {
    const response = await httpClient.post<Blob>(`${BASE}/impact/export`, body, {
      responseType: 'blob',
    })
    const disposition = response.headers['content-disposition']
    const filename =
      filenameFromContentDisposition(typeof disposition === 'string' ? disposition : undefined) ??
      'tac-dong-gia-bao-bi.xlsx'
    const objectUrl = URL.createObjectURL(response.data)
    try {
      const anchor = document.createElement('a')
      anchor.href = objectUrl
      anchor.download = filename
      document.body.appendChild(anchor)
      anchor.click()
      anchor.remove()
    } finally {
      URL.revokeObjectURL(objectUrl)
    }
  } catch (error) {
    throw new Error(await readBlobErrorMessage(error), { cause: error })
  }
}
