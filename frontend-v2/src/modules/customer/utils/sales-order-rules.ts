import {
  PRODUCTION_REQUEST_STATUS_CODE as PR,
  PRODUCTION_STATUS_CODE as PS,
  SALES_ORDER_STATUS_CODE as S,
} from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'
import { formatMoney } from '@/shared/utils/format-money'

import type { SalesOrder, SalesOrderLine, SalesOrderPreviewLine } from '../types/sales-order'

/**
 * Luật thuần của đơn hàng CRM — khớp `backend/app/modules/sales_order/service.py`. Máy chủ mới là nơi quyết; các hàm ở
 * đây chỉ để màn bày đúng nút và hiện số tạm tính trước khi lưu.
 */

/** Đơn sửa được (máy chủ `EDITABLE`): Nháp, Trả lại. */
export const EDITABLE_ORDER_STATUSES: readonly number[] = [S.DRAFT, S.RETURNED]

export function isOrderEditable(status: number | undefined): boolean {
  return status === undefined || EDITABLE_ORDER_STATUSES.includes(status)
}

/** Gửi yêu cầu sản xuất: đơn đã duyệt (hoặc đang thực hiện) và chưa gửi / bị sản xuất từ chối. */
export function canRequestProduction(order: Pick<SalesOrder, 'status' | 'production_request_status'>): boolean {
  const approved = order.status === S.APPROVED || order.status === S.IN_PROGRESS
  const notSent = order.production_request_status === PR.NOT_SENT || order.production_request_status === PR.REJECTED
  return approved && notSent
}

/** Thu hồi yêu cầu sản xuất: chỉ khi phía sản xuất chưa xác nhận. */
export function canWithdrawProduction(order: Pick<SalesOrder, 'production_request_status'>): boolean {
  return order.production_request_status === PR.UNCONFIRMED
}

/** Hủy đơn: chưa hủy / chưa hoàn thành và chưa nằm bên sản xuất (đã gửi thì thu hồi trước). */
export function canCancelOrder(order: Pick<SalesOrder, 'status' | 'production_request_status'>): boolean {
  if (order.status === S.CANCELLED || order.status === S.COMPLETED) return false
  return order.production_request_status !== PR.UNCONFIRMED && order.production_request_status !== PR.CONFIRMED
}

/** Làm tròn nửa lên 2 số lẻ như `Decimal.quantize(ROUND_HALF_UP)` của máy chủ (0,005 → 0,01). */
export function roundHalfUp2(value: number): number {
  if (!Number.isFinite(value)) return 0
  const sign = value < 0 ? -1 : 1
  //  Nhân thêm (1 + EPSILON): 1,005 × 100 ra 100,49999999999999 trong số thực nhị phân, làm tròn thẳng là mất một xu
  //  so với máy chủ (tính bằng số thập phân đúng).
  return (sign * Math.round(Math.abs(value) * 100 * (1 + Number.EPSILON))) / 100
}

function toNonNegative(value: unknown): number {
  const num = Number(value)
  return Number.isFinite(num) && num > 0 ? num : 0
}

export type LineAmountBreakdown = { gross: number; discount: number; vat: number; amount: number }

/**
 * Thành tiền tạm tính một dòng — cùng công thức máy chủ: SL × đơn giá − chiết khấu (làm tròn 2 số lẻ) + thuế trên phần sau
 * chiết khấu (làm tròn 2 số lẻ). Số âm / không phải số coi là 0, chiết khấu kẹp ở 100 %.
 */
export function computeLineAmount(
  line: Pick<SalesOrderLine, 'qty' | 'unit_price' | 'discount_pct' | 'vat_pct'>,
): LineAmountBreakdown {
  const gross = toNonNegative(line.qty) * toNonNegative(line.unit_price)
  const discountPct = Math.min(toNonNegative(line.discount_pct), 100)
  const discount = roundHalfUp2((gross * discountPct) / 100)
  const vat = roundHalfUp2(((gross - discount) * toNonNegative(line.vat_pct)) / 100)
  return { gross, discount, vat, amount: roundHalfUp2(gross - discount + vat) }
}

/** Tổng tạm tính (nguyên tệ) của các dòng có mã hàng. */
export function sumLineAmounts(lines: Pick<SalesOrderLine, 'product_code' | 'qty' | 'unit_price' | 'discount_pct' | 'vat_pct'>[]) {
  return roundHalfUp2(lines.filter((ln) => ln.product_code).reduce((sum, ln) => sum + computeLineAmount(ln).amount, 0))
}

/** Tổng số lượng và thành tiền của khung Hàng hóa trên danh sách đơn (ô thiếu / hỏng coi là 0). */
export function sumPreviewLines(lines: Pick<SalesOrderPreviewLine, 'qty' | 'amount'>[]) {
  return lines.reduce(
    (acc, ln) => ({
      //  Số lượng giữ 3 số lẻ như cột DECIMAL(18,3): 0,1 + 0,2 không được ra 0,30000000000000004.
      qty: Math.round((acc.qty + (Number(ln.qty) || 0)) * 1000) / 1000,
      amount: roundHalfUp2(acc.amount + (Number(ln.amount) || 0)),
    }),
    { qty: 0, amount: 0 },
  )
}

/** Nhãn hạn mức cạnh tên người duyệt: không có dòng hạn mức (`null`) là không giới hạn. */
export function describeApproverLimit(maxAmount: number | null | undefined): string {
  if (maxAmount === null || maxAmount === undefined) return 'Không giới hạn'
  return `Hạn mức ${formatMoney(maxAmount)}`
}

/** Đơn vượt hạn mức của người duyệt (máy chủ chặn lúc trình / duyệt bằng đúng phép so này). */
export function exceedsApproverLimit(amount: number, maxAmount: number | null | undefined): boolean {
  return maxAmount !== null && maxAmount !== undefined && amount > maxAmount
}

export function salesOrderStatusTone(status: number): StatusTone {
  switch (status) {
    case S.PENDING:
      return 'pending'
    case S.RETURNED:
      return 'returned'
    case S.APPROVED:
      return 'progress'
    case S.IN_PROGRESS:
      return 'active'
    case S.COMPLETED:
      return 'closed'
    case S.CANCELLED:
      return 'danger'
    default:
      return 'neutral'
  }
}

export function productionRequestTone(status: number): StatusTone {
  switch (status) {
    case PR.UNCONFIRMED:
      return 'pending'
    case PR.CONFIRMED:
      return 'done'
    case PR.REJECTED:
      return 'returned'
    case PR.CANCELLED:
      return 'danger'
    default:
      return 'neutral'
  }
}

export function productionStatusTone(status: number): StatusTone {
  switch (status) {
    case PS.IN_PROGRESS:
      return 'active'
    case PS.PAUSED:
      return 'pending'
    case PS.DONE:
      return 'closed'
    default:
      return 'neutral'
  }
}

/** Tổng tiền các dòng có mã hàng: giá trị đặt hàng trước thuế (sau chiết khấu), tiền thuế, tổng sau thuế. */
export function sumLineMoney(
  lines: Pick<SalesOrderLine, 'product_code' | 'qty' | 'unit_price' | 'discount_pct' | 'vat_pct'>[],
): { subtotal: number; vat: number; total: number } {
  let subtotal = 0
  let vat = 0
  for (const ln of lines) {
    if (!ln.product_code) continue
    const m = computeLineAmount(ln)
    subtotal += m.gross - m.discount
    vat += m.vat
  }
  subtotal = roundHalfUp2(subtotal)
  vat = roundHalfUp2(vat)
  return { subtotal, vat, total: roundHalfUp2(subtotal + vat) }
}

/** Đơn giá sau VAT -> đơn giá chưa VAT (ô *Đơn giá (Sau VAT)* gõ giá chẵn trên hóa đơn), giữ 4 số lẻ như cột đơn giá. */
export function priceBeforeVat(priceAfterVat: number, vatPct: number): number {
  const after = toNonNegative(priceAfterVat)
  const rate = 1 + toNonNegative(vatPct) / 100
  return Math.round((after / rate) * 10_000) / 10_000
}

/**
 * Tiến độ một dòng hàng cho cột *Trạng thái*: đã nhận đủ / đang nhận / đã sẵn kho NCC / đang sản xuất (đơn đã gửi SX) /
 * chưa gửi sản xuất. Đọc từ các lần sản xuất của dòng.
 */
export function describeLineProgress(
  line: Pick<SalesOrderLine, 'qty'> &
    Partial<Pick<SalesOrderLine, 'stock_use_qty' | 'qty_delivered'>> & { batches?: { ready_qty: number; received_qty: number }[] },
  sentToProduction: boolean,
): { label: string; tone: StatusTone } {
  const ready = (line.batches ?? []).reduce((s, b) => s + (Number(b.ready_qty) || 0), 0)
  const received = (line.batches ?? []).reduce((s, b) => s + (Number(b.received_qty) || 0), 0)
  const qty = toNonNegative(line.qty)
  //  Dòng lấy đủ từ tồn kho không đi qua sản xuất.
  if (qty > 0 && toNonNegative(line.stock_use_qty) >= qty) {
    return toNonNegative(line.qty_delivered) >= qty ? { label: 'Đã xuất kho', tone: 'done' } : { label: 'Lấy từ tồn kho', tone: 'partial' }
  }
  if (qty > 0 && received >= qty) return { label: 'Đã nhận đủ', tone: 'done' }
  if (received > 0) return { label: 'Đang nhận hàng', tone: 'active' }
  if (ready > 0) return { label: 'Đã sẵn kho NCC', tone: 'progress' }
  if (sentToProduction) return { label: 'Đang sản xuất', tone: 'handoff' }
  return { label: 'Chưa gửi SX', tone: 'neutral' }
}

/** Số ngày giữa hai ngày `YYYY-MM-DD` (sau − trước); thiếu một trong hai thì `null`. */
export function daysBetween(from: string | null | undefined, to: string | null | undefined): number | null {
  if (!from || !to) return null
  const a = Date.parse(`${from.slice(0, 10)}T00:00:00Z`)
  const b = Date.parse(`${to.slice(0, 10)}T00:00:00Z`)
  if (Number.isNaN(a) || Number.isNaN(b)) return null
  return Math.round((b - a) / 86_400_000)
}

/** Cộng số ngày vào một ngày `YYYY-MM-DD`; thiếu ngày gốc hoặc số ngày không dương thì `null`. */
export function addDays(base: string | null | undefined, days: number): string | null {
  if (!base || !(days > 0)) return null
  const t = Date.parse(`${base.slice(0, 10)}T00:00:00Z`)
  if (Number.isNaN(t)) return null
  return new Date(t + days * 86_400_000).toISOString().slice(0, 10)
}

/** Trạng thái giao của một lần: đã nhận (có SL nhận) · sẵn kho NCC (có SL sẵn kho) · chờ sản xuất. */
export function describeBatchStatus(batch: { ready_qty: number; received_qty: number }): { label: string; tone: StatusTone } {
  if (Number(batch.received_qty) > 0) return { label: 'Đã nhận', tone: 'done' }
  if (Number(batch.ready_qty) > 0) return { label: 'Sẵn kho NCC', tone: 'progress' }
  return { label: 'Chờ sản xuất', tone: 'neutral' }
}
