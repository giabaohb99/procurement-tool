import { useMyTasks } from '@/modules/approval/hooks/use-approvals'
import type { MyTask } from '@/modules/approval/types/approval'

/**
 * Việc duyệt đang chờ CỦA TÔI trên một phiếu kho (phase-02 mục 12.5): máy chủ báo id việc ở `review.my_task_id`, hộp duyệt
 * chung cần đủ `MyTask` (bấm thay ai theo ủy quyền, ai trình) nên đọc từ hộp việc của tôi, lọc loại `stock_doc`.
 * Không có id việc thì không gọi gì.
 */
export function useStockDocTask(myTaskId: number | null | undefined): MyTask | null {
  const { data } = useMyTasks('stock_doc', Boolean(myTaskId))
  if (!myTaskId) return null
  return data?.items.find((task) => task.id === myTaskId) ?? null
}
