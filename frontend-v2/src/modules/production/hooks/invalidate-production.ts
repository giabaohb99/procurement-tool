import type { QueryClient, QueryKey } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'

/**
 * Làm mới theo TIỀN TỐ các gốc truy vấn vừa bị ghi (trúng cả danh sách lẫn chi tiết) **và** lịch sử thay đổi: mọi lần ghi định
 * mức hay cặp mã đều đẻ dòng nhật ký, nên phần Lịch sử đang mở phải tự tải lại; số tóm tắt trên các thẻ của trang mã cũng vậy.
 */
export function invalidateProductData(queryClient: QueryClient, root: QueryKey): Promise<unknown> {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: root }),
    queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory }),
    queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductSectionSummary }),
  ])
}
