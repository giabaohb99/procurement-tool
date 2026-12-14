import {
  OUTSOURCE_ORDER_STATUS_CODE as OS,
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_STATUS_CODE as PS,
} from '@/shared/constants/statuses'
import { formatQuantity } from '@/shared/utils/format-money'
import type { OutsourceOrder } from '../types/outsource-order'
import type { ProductionOrder } from '../types/production-order'

export type ProgressStepState = 'done' | 'current' | 'pending' | 'blocked'

export type ProgressStep = {
  key: 'received' | 'checks' | 'confirm' | 'materials' | 'outsource' | 'produced' | 'qc' | 'stocked'
  label: string
  state: ProgressStepState
  /** Số phụ dưới nhãn (vd "5/7", "1.200/2.000"); rỗng = không có. */
  detail: string
}

type ProgressInput = {
  order: Pick<
    ProductionOrder,
    | 'confirm_status'
    | 'confirm_status_label'
    | 'production_status'
    | 'all_orders_created'
    | 'checks_passed'
    | 'checks_total'
    | 'total_needed'
    | 'total_produced'
    | 'total_stocked'
    | 'lines'
  >
  /** `enough` của kế hoạch NVL; `undefined` = chưa nạp (tab Vật tư chưa mở). */
  materialsEnough?: boolean
  /** Lệnh gia công của đơn (để biết phần đã KCS / đã xử lý); bỏ trống = chưa nạp. */
  outsourceOrders?: Pick<OutsourceOrder, 'status' | 'qty_produced' | 'qty_stocked' | 'qty_defect'>[]
}

const LABELS: Record<ProgressStep['key'], string> = {
  received: 'Tiếp nhận',
  checks: 'Kiểm điều kiện',
  confirm: 'Xác nhận',
  materials: 'Vật tư',
  outsource: 'Lệnh gia công',
  produced: 'Có hàng',
  qc: 'KCS',
  stocked: 'Nhập kho',
}

const ratio = (done: number, total: number) => (total > 0 ? `${formatQuantity(done)}/${formatQuantity(total)}` : '')

/**
 * Dải tiến trình của một đơn sản xuất (kiểu MISA): Tiếp nhận → Kiểm điều kiện → Xác nhận → Vật tư → Lệnh gia công → Có hàng →
 * KCS → Nhập kho, suy ra từ dữ liệu đơn chứ không lưu riêng.
 *
 * - Mỗi bước tự quyết *xong* hay *chưa*; bước chưa xong ĐẦU TIÊN là *đang làm*, còn lại là *chưa tới* — nên một bước sau đã
 *   xong (lập lệnh trước khi đủ vật tư) vẫn hiện xong, đúng thực tế điều phối song song.
 * - Đơn bị từ chối / đã hủy: bước Xác nhận *chặn* (mang nhãn trạng thái), mọi bước sau *chưa tới*.
 * - Đơn đã hoàn thành: mọi bước sau Xác nhận đều xong, dù số liệu lệch dung sai.
 */
export function deriveProductionProgress({ order, materialsEnough, outsourceOrders }: ProgressInput): ProgressStep[] {
  const blocked = order.confirm_status === PC.REJECTED || order.confirm_status === PC.CANCELLED
  const confirmed = order.confirm_status === PC.CONFIRMED
  const finished = confirmed && order.production_status === PS.DONE
  const lines = order.lines ?? []
  const needed = lines.length ? lines.reduce((s, l) => s + (l.qty_needed || 0), 0) : order.total_needed || 0
  const planned = lines.reduce((s, l) => s + (l.qty_planned || 0), 0)
  const produced = order.total_produced || 0
  const stocked = order.total_stocked || 0
  const live = (outsourceOrders ?? []).filter((o) => o.status !== OS.CANCELLED)
  const processed = live.reduce((s, o) => s + (o.qty_stocked || 0) + (o.qty_defect || 0), 0)
  const checksDone = order.checks_total > 0 && order.checks_passed >= order.checks_total

  const done: Record<ProgressStep['key'], boolean> = {
    received: true,
    checks: checksDone,
    confirm: confirmed,
    materials: finished || (confirmed && materialsEnough === true),
    outsource: finished || (confirmed && (order.all_orders_created || (needed > 0 && planned >= needed))),
    produced: finished || (confirmed && needed > 0 && produced >= needed),
    qc: finished || (confirmed && produced > 0 && processed >= produced),
    stocked: finished,
  }
  const detail: Record<ProgressStep['key'], string> = {
    received: '',
    checks: order.checks_total > 0 ? `${order.checks_passed}/${order.checks_total}` : '',
    confirm: blocked ? order.confirm_status_label : '',
    materials: confirmed && materialsEnough === false ? 'Còn thiếu' : '',
    outsource: confirmed ? ratio(planned, needed) : '',
    produced: confirmed && produced > 0 ? ratio(produced, needed) : '',
    qc: confirmed && produced > 0 && outsourceOrders ? ratio(processed, produced) : '',
    stocked: confirmed && stocked > 0 ? ratio(stocked, needed) : '',
  }

  const keys = Object.keys(LABELS) as ProgressStep['key'][]
  let currentTaken = false
  return keys.map((key) => {
    let state: ProgressStepState
    if (blocked && key === 'confirm') state = 'blocked'
    else if (blocked && keys.indexOf(key) > keys.indexOf('confirm')) state = 'pending'
    else if (done[key]) state = 'done'
    else if (!currentTaken && !blocked) {
      state = 'current'
      currentTaken = true
    } else state = 'pending'
    return { key, label: LABELS[key], state, detail: detail[key] }
  })
}
