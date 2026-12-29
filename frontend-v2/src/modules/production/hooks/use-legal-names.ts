import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { legalApi, listLegalDocumentsExpiring } from '../api/legal-api'
import type { LegalExpiringParams, LegalNameListParams, LegalRecordListParams } from '../types/legal'

const ONE_MINUTE = 60 * 1000

/** Danh sách tên pháp lý (xếp, lọc, phân trang tại máy chủ). Gọi kèm `enabled: can('legal_name','read')`. */
export function useLegalNameList(params: LegalNameListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.legalNames(params as Record<string, unknown>),
    queryFn: () => legalApi.list(params),
    placeholderData: keepPreviousData,
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
    enabled,
  })
}

/** Danh sách theo hồ sơ (B10): lọc, xếp, phân trang tại máy chủ. */
export function useLegalRecordList(params: LegalRecordListParams) {
  return useQuery({
    queryKey: queryKeys.production.legalRecords(params),
    queryFn: () => legalApi.listRecords(params),
    placeholderData: keepPreviousData,
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
  })
}

/** Chi tiết một tên: hồ sơ, bên, phạm vi, giấy (cả giấy ngưng) trong MỘT lượt gọi. */
export function useLegalName(id: number | null, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.legalName(id ?? 0),
    queryFn: () => legalApi.get(id as number),
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
    enabled: enabled && id !== null && id > 0,
  })
}

/** Mọi pháp lý của một mã, kèm hồ sơ, bên, phạm vi; pháp lý chính đứng đầu. */
export function useProductLegalNames(productId: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.productLegalNames(productId),
    queryFn: () => legalApi.listOfProduct(productId),
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
    enabled: enabled && productId > 0,
  })
}

/** Tab *Mã đang gắn*: mã mang tên này, phân trang tại máy chủ. */
export function useLegalNameProducts(id: number, page: number, pageSize: number, enabled: boolean) {
  const params = { page, page_size: pageSize }
  return useQuery({
    queryKey: queryKeys.production.legalNameProducts(id, params),
    queryFn: () => legalApi.listProducts(id, params),
    placeholderData: keepPreviousData,
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
    enabled: enabled && id > 0,
  })
}

/** Tab *Giấy sắp hết hạn* (B11): đường `/api/legal-documents/expiring` qua hàm riêng của màn này. */
export function useLegalDocumentsExpiring(params: LegalExpiringParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.production.legalDocsExpiring(params as Record<string, unknown>),
    queryFn: () => listLegalDocumentsExpiring(params),
    placeholderData: keepPreviousData,
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
    enabled,
  })
}

/**
 * Kiểm pháp lý MỘT mã kèm từng hồ sơ (tab Pháp lý của trang mã). Chỉ gọi khi tab mở (tab dựng lười) và có `legal_name.read`;
 * đường chỉ đọc, không ghi nhật ký. Mọi thao tác ghi pháp lý làm mới gốc `allLegal` nên kết quả tự tải lại.
 */
export function useLegalCheck(productId: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.legalCheck(productId),
    queryFn: async () => (await legalApi.checkProduct(productId))[String(productId)] ?? null,
    staleTime: ONE_MINUTE,
    refetchOnWindowFocus: false,
    enabled: enabled && productId > 0,
  })
}

/** Danh mục đang có vài trăm tên; quá số này mới cần tra theo từ khóa. */
const PICKER_LIMIT = 2000

/** Ô chọn tên pháp lý: nạp sẵn MỌI tên đang dùng, để mở ô ra là chọn được ngay (duoc-CR-900); tìm chạy tại chỗ. */
export function useLegalNamePicker() {
  const { data, isLoading, isError } = useLegalNameList({ is_active: true, page_size: PICKER_LIMIT })
  return { names: data?.items ?? [], isLoading, isError }
}
