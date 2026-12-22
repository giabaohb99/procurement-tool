import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockApi } from '../api/stock-api'
import { warehouseSiteApi } from '../api/warehouse-site-api'
import type { InternalMovePayload } from '../types/stock-doc'
import type {
  QcDonePayload,
  SiteCreatePayload,
  SiteUpdatePayload,
  SubWarehouse,
  WarehouseSite,
} from '../types/warehouse-site'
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

/** Báo từng bước đã xong cho hộp thoại, để lưu dừng giữa chừng thì bấm Lưu lần nữa chỉ gửi phần còn lại (rà phần B, C2). */
export interface SiteSaveProgress {
  /** Kho vật lý đã lưu. */
  onSiteSaved?: (site: WarehouseSite) => void
  /** Một việc của bảng kho con đã xong; `created` là kho con máy chủ trả về cho việc tạo. */
  onSubSaved?: (op: SubSaveOperation, created: SubWarehouse | null) => void
}

/**
 * Lưu hộp thoại Thêm / sửa kho: kho vật lý trước, rồi lần lượt từng việc của bảng kho con. Chạy tuần tự để lỗi ở việc thứ n
 * dừng ngay; mỗi bước xong báo qua `SiteSaveProgress` để hộp ghi ngay vào bảng của nó.
 */
export function useSaveWarehouseSite() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (
      input:
        | ({ siteId: null; site: SiteCreatePayload; subOps: SubSaveOperation[] } & SiteSaveProgress)
        | ({ siteId: number; site: SiteUpdatePayload; subOps: SubSaveOperation[] } & SiteSaveProgress),
    ) => {
      const saved =
        input.siteId === null
          ? await warehouseSiteApi.createSite(input.site)
          : await warehouseSiteApi.updateSite(input.siteId, input.site)
      input.onSiteSaved?.(saved)
      const targetId = input.siteId ?? saved.id
      const { subOps } = input
      for (const op of subOps) {
        let created: SubWarehouse | null = null
        if (op.type === 'create') created = await warehouseSiteApi.createSub(targetId, op.payload)
        else if (op.type === 'update') await warehouseSiteApi.updateSub(op.id, op.payload)
        else await warehouseSiteApi.deleteSub(op.id)
        input.onSubSaved?.(op, created)
      }
      return saved
    },
    onSettled: (_data, _error, variables) => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.warehouseTree() })
      //  Ô chọn kho của phiếu kho, tồn kho, nhận hàng đọc danh mục qua khóa riêng: đổi kho con phải thấy ngay ở đó.
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockWarehouses() })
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

/**
 * *Chuyển giữa kho con* (tệp 05 D15): ghi nhận nội bộ, sổ ghi ngay. Xong thì nạp lại bảng tồn của kho, cây kho (số mã của kho
 * con), tồn kho theo dòng (ô chọn dòng của chính hộp này) và danh sách phiếu.
 */
export function useInternalMove(siteId: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: InternalMovePayload) => stockApi.internalMove(payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.siteMatrixAll(siteId) })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.warehouseTree() })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockBalancesAll() })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockSerialsAll() })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDocsAll() })
    },
  })
}
