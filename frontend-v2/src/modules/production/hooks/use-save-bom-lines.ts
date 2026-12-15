import { useMutation, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomDetail, BomLinePayload } from '../types/bom'

/** Bản đã tải không có `lines_signature` (máy chủ cũ, hoặc dữ liệu hỏng): khung bảo vệ 409 không hoạt động nên KHÔNG cho lưu dòng. */
export class MissingLinesSignatureError extends Error {
  constructor() {
    super('Bản đang mở chưa có chữ ký dòng, hãy tải lại trang rồi sửa tiếp')
    this.name = 'MissingLinesSignatureError'
  }
}

/** Nút *Lưu* dòng chỉ bật khi bản đã tải có chữ ký dòng (rà mã N4): thiếu chữ ký thì `PUT lines` im lặng bỏ kiểm và có thể xóa dòng người khác. */
export function canSaveBomLines(bom: Pick<BomDetail, 'lines_signature'> | null | undefined): boolean {
  return Boolean(bom?.lines_signature)
}

/**
 * Lưu CẢ BỘ dòng của một bản, luôn kèm chữ ký lúc mở (duoc-CR-824, BE-2). Lưu xong GHI LẠI chi tiết máy chủ trả (chữ ký mới) vào bộ
 * nhớ đệm của `useBom` (staleTime 5 phút): không thì lần lưu sau mang chữ ký cũ và tự dính 409 dù không ai khác sửa. Danh sách bản
 * và lịch sử làm mới; chi tiết KHÔNG tải lại (khỏi ghi thêm dấu *Xem công thức*).
 */
export function useSaveBomLines() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ bom, items }: { bom: Pick<BomDetail, 'id' | 'lines_signature'>; items: BomLinePayload[] }) => {
      if (!canSaveBomLines(bom)) throw new MissingLinesSignatureError()
      return bomApi.saveLines(bom.id, items, bom.lines_signature)
    },
    onSuccess: (detail) => {
      queryClient.setQueryData(queryKeys.production.bom(detail.id), detail)
      void queryClient.invalidateQueries({
        queryKey: queryKeys.production.allBoms,
        predicate: (query) => query.queryKey[2] !== 'detail',
      })
      void queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory })
    },
  })
}
