import type { OrderLineChecks } from '../types/production-order'

/** Máy chủ đã trả bốn ô nhãn, vật tư bao bì chưa; bản cũ thì các nơi dùng ẩn cả nhóm. */
export function hasLineChecks(line: Partial<OrderLineChecks>): line is OrderLineChecks {
  return line.label_approval !== undefined
}
