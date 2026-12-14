import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { productSupplierCodeApi as api } from '../api/product-supplier-code-api'
import type {
  ProductSupplierCodeInput,
  ProductSupplierCodeListParams,
  ProductSupplierCodePatch,
} from '../types/product-supplier-code'
import { invalidateProductData } from './invalidate-production'

/** Danh sách cặp mã. Gọi kèm `enabled` theo `bom.read` hoặc `supplier.read` (một trong hai là đọc được). */
export function useProductSupplierCodes(
  params: ProductSupplierCodeListParams,
  options: { enabled?: boolean } = {},
) {
  return useQuery({
    queryKey: queryKeys.production.supplierCodes(params as Record<string, unknown>),
    queryFn: () => api.list(params),
    placeholderData: keepPreviousData,
    refetchOnWindowFocus: false,
    enabled: options.enabled ?? true,
  })
}

/**
 * Bảy thao tác ghi cặp mã. Mọi thao tác (cả duyệt ở màn duyệt) làm mới gốc `allSupplierCodes` và `allProductHistory`;
 * tab của mã và màn duyệt chung gốc nên duyệt ở bên nào bên kia cũng tải lại.
 */
export function useSupplierCodeMutations() {
  const queryClient = useQueryClient()
  const onSuccess = () => invalidateProductData(queryClient, queryKeys.production.allSupplierCodes)
  return {
    create: useMutation({ mutationFn: (b: ProductSupplierCodeInput) => api.create(b), onSuccess }),
    update: useMutation({
      mutationFn: (v: { id: number; patch: ProductSupplierCodePatch }) => api.update(v.id, v.patch),
      onSuccess,
    }),
    remove: useMutation({ mutationFn: (id: number) => api.remove(id), onSuccess }),
    setDefault: useMutation({ mutationFn: (id: number) => api.setDefault(id), onSuccess }),
    stop: useMutation({
      mutationFn: (v: { id: number; note?: string }) => api.stop(v.id, v.note),
      onSuccess,
    }),
    reopen: useMutation({ mutationFn: (id: number) => api.reopen(id), onSuccess }),
    approve: useMutation({ mutationFn: (ids: number[]) => api.approve(ids), onSuccess }),
  }
}
