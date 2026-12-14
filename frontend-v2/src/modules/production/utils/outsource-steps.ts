import { OUTSOURCE_ORDER_STATUS, OUTSOURCE_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import type { OutsourceOrder } from '../types/outsource-order'
import type { ProgressStepState } from './production-progress'

export type OutsourceStep = { value: number; label: string; state: ProgressStepState }

/** Hai mã rẽ khỏi luồng chính: không có chỗ trong chuỗi, hiện thành bước chặn ở cuối. */
const BRANCH: number[] = [S.PAUSED, S.CANCELLED]

/**
 * Lệnh đang tạm ngưng thì "đứng" ở bước nào của luồng chính — y luật máy chủ dùng khi chạy lại (`set_paused`): NCC đã báo có
 * hàng thì Đủ điều kiện nhận hàng, đã có ngày hẹn thì Đang SX, còn lại Chưa có lịch SX.
 */
export function resumeStatusOf(order: Pick<OutsourceOrder, 'qty_produced' | 'expected_date'>): number {
  if ((order.qty_produced || 0) > 0) return S.READY
  return order.expected_date ? S.IN_PRODUCTION : S.NO_SCHEDULE
}

/**
 * Bước của lệnh gia công theo bộ mã sinh từ backend (thứ tự `sort_order`): năm bước luồng chính Chưa gửi đơn → Chưa có lịch SX →
 * Đang SX → Đủ điều kiện nhận hàng → Hoàn thành; lệnh tạm ngưng / hủy có thêm một bước *chặn* ở cuối mang nhãn đó.
 * Lệnh hủy không biết đã đi tới đâu nên mọi bước luồng chính để *chưa tới*.
 */
export function deriveOutsourceSteps(
  order: Pick<OutsourceOrder, 'status' | 'qty_produced' | 'expected_date'>,
): OutsourceStep[] {
  const main = OUTSOURCE_ORDER_STATUS.filter((o) => !BRANCH.includes(Number(o.value)))
    .slice()
    .sort((a, b) => a.sort_order - b.sort_order)
  const at = order.status === S.PAUSED ? resumeStatusOf(order) : order.status
  const atIndex = order.status === S.CANCELLED ? -1 : main.findIndex((o) => Number(o.value) === at)
  const steps: OutsourceStep[] = main.map((o, i) => ({
    value: Number(o.value),
    label: o.label,
    state:
      atIndex < 0
        ? 'pending'
        : i < atIndex || (i === atIndex && at === S.DONE)
          ? 'done'
          : i === atIndex
            ? 'current'
            : 'pending',
  }))
  if (BRANCH.includes(order.status)) {
    const branch = OUTSOURCE_ORDER_STATUS.find((o) => Number(o.value) === order.status)
    steps.push({ value: order.status, label: branch?.label ?? '', state: 'blocked' })
  }
  return steps
}
