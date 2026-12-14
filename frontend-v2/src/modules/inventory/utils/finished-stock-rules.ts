import { appRoutes } from '@/shared/constants/app-routes'
import { LOT_EXPIRY_STATE_CODE as LE, STOCK_PLAN_STATUS_CODE as SP } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'
import type { FinishedLot, FinishedLotInput, StockPlan, StockPlanAllocation, StockPlanLine, StockSlot, UnassignedStock } from '../types/finished-stock'

/** Còn hạn xanh · sắp hết hạn hổ phách · hết hạn đỏ · chưa khai HSD xám. */
export function expiryTone(state: number): StatusTone {
  if (state === LE.VALID) return 'done'
  if (state === LE.NEAR_EXPIRY) return 'pending'
  if (state === LE.EXPIRED) return 'danger'
  return 'neutral'
}

/** Trạng thái phương án — mốc liền kề khác tông. */
export function stockPlanTone(status: number): StatusTone {
  switch (status) {
    case SP.PENDING:
      return 'pending'
    case SP.APPROVED:
      return 'handoff'
    case SP.RETURNED:
      return 'returned'
    case SP.ISSUED:
      return 'done'
    case SP.CANCELLED:
      return 'danger'
    default:
      return 'neutral'
  }
}

/** Tên gọi của một lô: số lô; chưa có thì lần nhập kho; hàng chưa khai lô thì nói rõ. */
export function describeLot(lot: Pick<FinishedLot, 'lot_no'> & { receipt_code?: string; lot_id?: number }): string {
  if (lot.lot_no) return lot.lot_no
  if (lot.lot_id === 0) return 'Chưa khai lô'
  return lot.receipt_code ? `${lot.receipt_code} (chưa có số lô)` : 'Chưa có số lô'
}

/** Câu ngắn cạnh HSD: "còn 45 ngày", "quá hạn 3 ngày". */
export function describeDaysLeft(daysLeft: number | null): string {
  if (daysLeft === null) return ''
  if (daysLeft < 0) return `quá hạn ${-daysLeft} ngày`
  return daysLeft === 0 ? 'hết hạn hôm nay' : `còn ${daysLeft.toLocaleString('vi-VN')} ngày`
}

export type StockPlanActions = { decide: boolean; returnBack: boolean; transfer: boolean; issue: boolean }

/** Nút được bày theo trạng thái và quyền. Trả lại được cả khi đã duyệt, miễn chưa xuất kho. */
export function deriveStockPlanActions(
  plan: Pick<StockPlan, 'status' | 'needs_transfer' | 'can_decide'>,
  canWrite: boolean,
): StockPlanActions {
  const approved = plan.status === SP.APPROVED
  return {
    decide: plan.status === SP.PENDING && !!plan.can_decide,
    returnBack: (plan.status === SP.PENDING || approved) && !!plan.can_decide,
    transfer: approved && plan.needs_transfer && canWrite,
    issue: approved && !plan.needs_transfer && canWrite,
  }
}

export const slotKey = (slot: Pick<StockSlot, 'lot_id' | 'warehouse_code'>) => `${slot.lot_id}|${slot.warehouse_code}`

/** Số đang lấy của từng chỗ hàng, theo từng dòng đơn hàng: `{id dòng: {khóa chỗ hàng: SL}}`. */
export type AllocationDraft = Record<number, Record<string, number>>

export function toAllocationDraft(lines: StockPlanLine[]): AllocationDraft {
  const draft: AllocationDraft = {}
  for (const ln of lines) {
    const group = (draft[ln.sales_order_line_id] ??= {})
    group[slotKey(ln)] = (group[slotKey(ln)] ?? 0) + ln.qty
  }
  return draft
}

export function sumAllocated(group: Record<string, number> | undefined): number {
  const total = Object.values(group ?? {}).reduce((sum, n) => sum + (Number(n) || 0), 0)
  return Math.round(total * 1000) / 1000
}

/** Dựng danh sách gửi lên từ bản đang sửa; `warehouses` là kho giao của từng dòng đơn hàng. */
export function buildAllocations(draft: AllocationDraft, warehouses: Record<number, string>): StockPlanAllocation[] {
  return Object.entries(draft).flatMap(([lineId, group]) =>
    Object.entries(group)
      .filter(([, qty]) => Number(qty) > 0)
      .map(([key, qty]) => {
        const cut = key.indexOf('|')
        return {
          sales_order_line_id: Number(lineId),
          lot_id: Number(key.slice(0, cut)),
          warehouse_code: key.slice(cut + 1),
          to_warehouse_code: warehouses[Number(lineId)] ?? '',
          qty: Number(qty),
        }
      }),
  )
}

/** Câu lỗi đầu tiên của biểu mẫu khai lô, `null` khi đủ. */
export function validateLotInput(body: FinishedLotInput): string | null {
  if (!body.company_id) return 'Chọn công ty sở hữu hàng'
  if (!body.warehouse_code) return 'Chọn kho đang chứa'
  if (!body.product_code) return 'Chọn mã hàng'
  if (!body.lot_no.trim()) return 'Nhập số lô'
  if (!(Number(body.qty) > 0)) return 'Số lượng phải lớn hơn 0'
  if (body.mfg_date && body.expiry_date && body.expiry_date < body.mfg_date) return 'Hạn sử dụng trước ngày sản xuất'
  return null
}

/** Đường sang trang khai lô với sẵn công ty, kho, mã, số lượng của phần hàng chưa có lô. */
export function buildAssignLotHref(row: UnassignedStock): string {
  const query = new URLSearchParams({
    product: row.product_code,
    warehouse: row.warehouse_code,
    company: String(row.company_id),
    qty: String(row.qty),
  })
  return `${appRoutes.inventory.finishedLotNew}?${query.toString()}`
}
