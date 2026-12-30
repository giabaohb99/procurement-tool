import { useMutation, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomCreatePayload, BomDetail, BomHeaderPatch } from '../types/bom'

/**
 * Lập bản mới, lập bản sửa, nhân bản, xóa nháp, sửa đầu phiếu (duoc-CR-824, đợt 1b). Mọi thao tác làm mới gốc `allBoms` (danh sách bản của mã)
 * và lịch sử. Đường ghi trả chi tiết thì GHI VÀO bộ nhớ đệm `bom(id)` để trang không phải tải lại (và khỏi ghi thêm một lượt *xem công thức*).
 */
export function useBomMutations() {
  const queryClient = useQueryClient()
  //  Làm mới danh sách bản và lịch sử nhưng KHÔNG tải lại chi tiết: chi tiết vừa được ghi vào bộ nhớ đệm, tải lại là thêm một lượt *xem công thức*.
  const refresh = () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: queryKeys.production.allBoms, predicate: (q) => q.queryKey[2] !== 'detail' }),
      queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory }),
      queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductSectionSummary }),
    ])
  const cacheDetail = (detail: BomDetail) => queryClient.setQueryData(queryKeys.production.bom(detail.id), detail)

  return {
    create: useMutation({
      mutationFn: (payload: BomCreatePayload) => bomApi.create(payload),
      onSuccess: (detail) => {
        cacheDetail(detail)
        void refresh()
      },
    }),
    revise: useMutation({
      mutationFn: (id: number) => bomApi.revise(id),
      onSuccess: (result) => {
        cacheDetail(result.bom)
        void refresh()
      },
    }),
    duplicate: useMutation({
      mutationFn: (id: number) => bomApi.duplicate(id),
      onSuccess: (detail) => {
        cacheDetail(detail)
        void refresh()
      },
    }),
    remove: useMutation({
      mutationFn: (id: number) => bomApi.remove(id),
      onSuccess: (_data, id) => {
        //  Đánh dấu cũ chứ KHÔNG xóa: xóa lúc trang còn gắn thì `useBom` tải lại và ra 404 chớp trước khi điều hướng (rà mã G6).
        void queryClient.invalidateQueries({ queryKey: queryKeys.production.bom(id), refetchType: 'none' })
        void refresh()
      },
    }),
    fixLabels: useMutation({
      mutationFn: ({ id, items }: { id: number; items: { line_id: number | null; component_id: number }[] }) => bomApi.fixLabels(id, items),
      onSuccess: (detail) => {
        cacheDetail(detail)
        void refresh()
      },
    }),
    updateHeader: useMutation({
      mutationFn: ({ id, patch }: { id: number; patch: BomHeaderPatch }) => bomApi.updateHeader(id, patch),
      onSuccess: (detail) => {
        cacheDetail(detail)
        void refresh()
      },
    }),
  }
}
