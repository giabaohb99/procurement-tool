import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { legalApi, listLegalDocumentsExpiring } from '../api/legal-api'
import type { LegalExpiringParams, LegalNameListParams } from '../types/legal'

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

/** Ô chọn tên pháp lý: tìm tại máy chủ theo từ khóa (từ 2 ký tự, hoãn 300 ms), chỉ tên đang dùng. */
export function useLegalNamePicker(keyword: string, enabled: boolean) {
  const debounced = useDebouncedValue(keyword.trim(), 300)
  const active = enabled && debounced.length >= 2
  const query = useQuery({
    queryKey: queryKeys.production.legalNamePicker(debounced),
    queryFn: () => legalApi.list({ q: debounced, is_active: true, page_size: 30 }),
    enabled: active,
    staleTime: ONE_MINUTE,
  })
  return { names: active ? (query.data?.items ?? []) : [], isFetching: active && query.isFetching, isError: active && query.isError }
}
