import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { warehouseSiteApi } from '../api/warehouse-site-api'
import type { QcDonePayload, SiteCreatePayload, SiteUpdatePayload } from '../types/warehouse-site'
import type { SubSaveOperation } from '../utils/sub-warehouse-draft'

/** Danh mục kho dạng cây (màn 1, màn 2). Vài chục dòng, nạp trọn một lần rồi lọc tại chỗ. */
export function useWarehouseTree({ enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.warehouseTree(),
    queryFn: warehouseSiteApi.getTree,
    enabled,
  })
}

/** Bảng tồn của một kho vật lý; lọc, phân trang tại máy chủ. `sub_id` trong `params` thì ra tồn riêng một kho con. */
export function useSiteMatrix<Row>(siteId: number, params: ListParams, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.siteMatrix(siteId, params),
    queryFn: () => warehouseSiteApi.getSiteMatrix<Row>(siteId, params),
    placeholderData: keepPreviousData,
    enabled: enabled && siteId > 0,
  })
}

/**
 * Lưu hộp thoại Thêm / sửa kho: kho vật lý trước, rồi lần lượt từng việc của bảng kho con. Chạy tuần tự để lỗi ở việc thứ n
 * dừng ngay, những việc trước đã lưu vẫn hiện đúng sau khi nạp lại.
 */
export function useSaveWarehouseSite() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (
      input:
        | { siteId: null; site: SiteCreatePayload; subOps: SubSaveOperation[] }
        | { siteId: number; site: SiteUpdatePayload; subOps: SubSaveOperation[] },
    ) => {
      const saved =
        input.siteId === null
          ? await warehouseSiteApi.createSite(input.site)
          : await warehouseSiteApi.updateSite(input.siteId, input.site)
      const targetId = input.siteId ?? saved.id
      const { subOps } = input
      for (const op of subOps) {
        if (op.type === 'create') await warehouseSiteApi.createSub(targetId, op.payload)
        else if (op.type === 'update') await warehouseSiteApi.updateSub(op.id, op.payload)
        else await warehouseSiteApi.deleteSub(op.id)
      }
      return saved
    },
    onSettled: (_data, _error, variables) => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.warehouseTree() })
      //  Ô chọn kho của phiếu kho, tồn kho, nhận hàng đọc danh mục qua khóa riêng: đổi kho con phải thấy ngay ở đó.
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockWarehouses() })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.warehouses() })
      if (variables.siteId) {
        void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.siteMatrixAll(variables.siteId) })
      }
    },
  })
}

/** *Kiểm xong* một mã ở kho con Chờ kiểm. */
export function useCompleteQc(siteId: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ subId, payload }: { subId: number; payload: QcDonePayload }) =>
      warehouseSiteApi.completeQc(subId, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.siteMatrixAll(siteId) })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.warehouseTree() })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDocsAll() })
    },
  })
}
