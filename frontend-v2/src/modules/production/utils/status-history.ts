import { PRODUCT_STATUS_CHANGE_STATE_CODE as S } from '@/shared/constants/statuses'
import type { ProductStatusChange } from '../types/product'

/** Một bước trong Lịch sử trạng thái: người gửi đổi trạng thái, hoặc người duyệt / người gửi xử lý yêu cầu đó. */
export type StatusStep =
  | { key: string; kind: 'request'; at: string; change: ProductStatusChange }
  | { key: string; kind: 'decision'; at: string; change: ProductStatusChange }

/** Một mục của Lịch sử trạng thái: một lần đổi, gồm cả các vòng yêu cầu chỉnh sửa rồi gửi lại. */
export type StatusThread = {
  key: string
  /** Lượt mới nhất của mục — dòng đầu (từ, sang, kết quả) lấy theo lượt này. */
  latest: ProductStatusChange
  /** Mọi bước, MỚI NHẤT trước. */
  steps: StatusStep[]
}

function toSteps(c: ProductStatusChange): StatusStep[] {
  const steps: StatusStep[] = [{ key: `${c.id}-r`, kind: 'request', at: c.requested_at, change: c }]
  //  Bước xử lý: người duyệt quyết định, hoặc người gửi tự hủy bỏ. Đổi ngay (không cần duyệt) thì không có bước này.
  const decidedByOther = c.decided_by > 0 && c.decided_by !== c.requested_by
  const hasDecision = c.has_decision ?? Boolean(c.decided_at && (decidedByOther || c.state === S.CANCELLED))
  if (c.decided_at && hasDecision) {
    steps.push({ key: `${c.id}-d`, kind: 'decision', at: c.decided_at, change: c })
  }
  return steps
}

/**
 * Gom các lượt đổi trạng thái thành mục (sổ `/ui` C-07): lượt bị **Yêu cầu chỉnh sửa** và lượt người gửi gửi lại ngay sau đó
 * là một mục. Trả mục MỚI NHẤT trước, trong mỗi mục bước mới nhất trước. `changes` theo thứ tự bất kỳ.
 */
export function buildStatusThreads(changes: ProductStatusChange[]): StatusThread[] {
  const ordered = [...changes].sort((a, b) => a.id - b.id)
  const threads: ProductStatusChange[][] = []
  for (const c of ordered) {
    const last = threads.at(-1)
    const prev = last?.at(-1)
    if (last && prev && prev.state === S.RETURNED && prev.requested_by === c.requested_by) last.push(c)
    else threads.push([c])
  }
  return threads
    .map((rows) => ({
      key: String(rows[0].id),
      latest: rows[rows.length - 1],
      steps: rows.flatMap(toSteps).reverse(),
    }))
    .reverse()
}
