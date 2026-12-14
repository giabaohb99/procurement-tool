import { STOCK_CHOICE_CODE as SC, STOCK_PLAN_STATUS_CODE as SP } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'
import { formatQuantity } from '@/shared/utils/format-money'
import type { SalesOrder, SalesOrderLine, StockCheckRow } from '../types/sales-order'
import { canRequestProduction } from './sales-order-rules'

type ChoiceLine = Pick<SalesOrderLine, 'product_code' | 'qty' | 'stock_choice' | 'stock_use_qty'>

const round3 = (value: number) => Math.round(value * 1000) / 1000
const show = (value: number) => formatQuantity(value) || '0'

/**
 * Ghép kết quả đối chiếu (chỉ có các dòng đã chọn mã) về đúng chỉ số của `lines`. Dòng vừa đổi mã mà kết quả mới chưa về thì
 * `undefined`, không hiện nhầm tồn của mã cũ.
 */
export function alignStockChecks(
  lines: Pick<SalesOrderLine, 'product_code'>[],
  rows: StockCheckRow[] | undefined,
): (StockCheckRow | undefined)[] {
  return lines.map((ln, i) => {
    if (!ln.product_code || !rows) return undefined
    const row = rows[lines.slice(0, i).filter((x) => x.product_code).length]
    return row?.product_code === ln.product_code ? row : undefined
  })
}

/** SL lấy từ tồn của một dòng (0 khi không chọn dùng tồn), không vượt SL đặt. */
export function stockUseOf(line: ChoiceLine): number {
  if (line.stock_choice !== SC.USE_STOCK) return 0
  return Math.min(Math.max(Number(line.stock_use_qty) || 0, 0), Number(line.qty) || 0)
}

/** SL còn phải sản xuất của một dòng. */
export function toProduceOf(line: ChoiceLine): number {
  return round3(Math.max((Number(line.qty) || 0) - stockUseOf(line), 0))
}

/** Dòng còn hàng trong kho mà Kinh doanh chưa chọn dùng hay không — máy chủ chặn trình duyệt. */
export function needsStockChoice(line: ChoiceLine, check: StockCheckRow | undefined): boolean {
  return Boolean(line.product_code) && line.stock_choice === SC.UNDECIDED && (check?.available ?? 0) > 0
}

/** Viên trạng thái của cột *Tồn kho* trên dòng hàng. */
export function describeLineStock(line: ChoiceLine, check: StockCheckRow | undefined): { label: string; tone: StatusTone } | null {
  if (!line.product_code || !(Number(line.qty) > 0)) return null
  const use = stockUseOf(line)
  if (line.stock_choice === SC.USE_STOCK && use > 0) {
    const rest = toProduceOf(line)
    return rest > 0
      ? { label: `Dùng tồn ${show(use)}, SX ${show(rest)}`, tone: 'partial' }
      : { label: `Dùng tồn ${show(use)}`, tone: 'done' }
  }
  if (line.stock_choice === SC.PRODUCE_ALL) return { label: 'Sản xuất toàn bộ', tone: 'progress' }
  if (!check) return null
  if (check.available <= 0) return { label: 'Hết tồn', tone: 'danger' }
  if (check.shortage > 0) return { label: `Còn ${show(check.available)}, thiếu ${show(check.shortage)}`, tone: 'returned' }
  return { label: `Đủ tồn (${show(check.available)})`, tone: 'pending' }
}

export type OrderStockSummary = {
  /** Dòng còn hàng mà chưa chọn. */
  undecided: number
  /** Mã không đủ tồn, kèm số thiếu so với SL đặt. */
  shortages: { product_code: string; missing: number }[]
  /** Có ít nhất một dòng còn hàng trong kho. */
  hasStock: boolean
  /** Đã có kết quả đối chiếu của mọi dòng có mã. */
  ready: boolean
}

/** Gom kết quả đối chiếu tồn của cả đơn để dựng câu cảnh báo phía trên bảng dòng hàng. */
export function summarizeOrderStock(lines: ChoiceLine[], checks: (StockCheckRow | undefined)[]): OrderStockSummary {
  const rows = lines.map((line, i) => ({ line, check: checks[i] })).filter((r) => r.line.product_code && Number(r.line.qty) > 0)
  const missing = new Map<string, number>()
  for (const { line, check } of rows) {
    if (check && check.shortage > 0) missing.set(line.product_code, round3((missing.get(line.product_code) ?? 0) + check.shortage))
  }
  return {
    undecided: rows.filter((r) => needsStockChoice(r.line, r.check)).length,
    shortages: [...missing].map(([product_code, value]) => ({ product_code, missing: value })),
    hasStock: rows.some((r) => (r.check?.available ?? 0) > 0),
    ready: rows.length > 0 && rows.every((r) => r.check),
  }
}

/** Câu cảnh báo tồn kho của đơn, `null` khi không có gì cần báo (đủ tồn và đã chọn xong). */
export function describeOrderStock(summary: OrderStockSummary): { title: string; body: string } | null {
  if (!summary.ready) return null
  if (summary.shortages.length) {
    const list = summary.shortages.slice(0, 6).map((s) => `${s.product_code} thiếu ${show(s.missing)}`)
    const more = summary.shortages.length > 6 ? `, và ${summary.shortages.length - 6} mã khác` : ''
    return {
      title: summary.hasStock ? 'Hàng không đủ tồn kho' : 'Chưa có hàng tồn kho cho đơn này',
      body: `${list.join(', ')}${more}. ${
        !summary.hasStock
          ? 'Đơn sẽ được lập đơn sản xuất toàn bộ khi gửi đi.'
          : summary.undecided > 0
            ? 'Chọn dùng phần đang có hay không; phần thiếu sẽ lập đơn sản xuất.'
            : 'Phần không lấy từ tồn sẽ lập đơn sản xuất khi gửi đi.'
      }`,
    }
  }
  if (summary.undecided > 0) {
    return { title: 'Kho đang đủ hàng cho đơn này', body: 'Chọn dùng tồn kho để giao ngay, hoặc sản xuất mới toàn bộ.' }
  }
  return null
}

/** Chọn nhanh cho mọi dòng: lấy tối đa phần đang có, phần thiếu sản xuất. Dòng không còn tồn thì sản xuất toàn bộ. */
export function takeAllStock<T extends ChoiceLine>(lines: T[], checks: (StockCheckRow | undefined)[]): T[] {
  return lines.map((line, i) => {
    const available = checks[i]?.available ?? 0
    if (!line.product_code) return line
    const use = Math.min(available, Number(line.qty) || 0)
    return use > 0
      ? { ...line, stock_choice: SC.USE_STOCK, stock_use_qty: use }
      : { ...line, stock_choice: SC.PRODUCE_ALL, stock_use_qty: 0 }
  })
}

/** Không dùng tồn cho dòng nào. */
export function produceAll<T extends ChoiceLine>(lines: T[]): T[] {
  return lines.map((line) => (line.product_code ? { ...line, stock_choice: SC.PRODUCE_ALL, stock_use_qty: 0 } : line))
}

export type SendPlan = {
  /** Còn phần phải sản xuất (cần Ngày sẵn kho NCC). */
  needsProduction: boolean
  /** Có phần lấy từ tồn, gửi Điều phối duyệt. */
  needsStockPlan: boolean
  label: string
  done: string
}

/** Đơn đã duyệt bấm gửi thì gửi những gì. `null` khi không có gì để gửi (đã gửi hết, hoặc phương án đang bị trả lại). */
export function planSend(order: SalesOrder): SendPlan | null {
  const plan = order.stock_plan ?? null
  if (!canRequestProduction(order) || plan?.status === SP.RETURNED) return null
  const lines = order.lines ?? []
  const needsProduction = lines.some((ln) => toProduceOf(ln) > 0)
  const needsStockPlan = !plan && lines.some((ln) => stockUseOf(ln) > 0)
  if (!needsProduction && !needsStockPlan) return null
  if (needsProduction && needsStockPlan) {
    return { needsProduction, needsStockPlan, label: 'Gửi sản xuất và dùng tồn', done: 'Đã gửi: Điều phối duyệt phần lấy tồn, phần thiếu thành đơn sản xuất' }
  }
  return needsStockPlan
    ? { needsProduction, needsStockPlan, label: 'Gửi duyệt dùng tồn kho', done: 'Đã gửi Điều phối sản xuất duyệt dùng tồn kho' }
    : { needsProduction, needsStockPlan, label: 'Gửi yêu cầu sản xuất', done: 'Đã gửi yêu cầu sản xuất' }
}

/** Đơn đã duyệt còn chọn lại dùng tồn được: chưa gửi gì đi, hoặc Điều phối vừa trả lại phương án. */
export function canRechooseStock(order: SalesOrder): boolean {
  if (order.stock_plan?.status === SP.RETURNED) return true
  return canRequestProduction(order) && !order.stock_plan
}
