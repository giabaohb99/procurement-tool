import { describe, expect, it } from 'vitest'

import { PRODUCTION_REQUEST_STATUS_CODE as PR, SALES_ORDER_STATUS_CODE as S, STOCK_CHOICE_CODE as SC, STOCK_PLAN_STATUS_CODE as SP } from '@/shared/constants/statuses'
import type { SalesOrder, StockCheckRow } from '../types/sales-order'
import {
  alignStockChecks,
  canRechooseStock,
  describeLineStock,
  describeOrderStock,
  needsStockChoice,
  planSend,
  stockUseOf,
  summarizeOrderStock,
  takeAllStock,
  toProduceOf,
} from './stock-choice'

const line = (qty: number, choice: number = SC.UNDECIDED, use = 0, product_code = 'HH1') => ({
  product_code,
  qty,
  stock_choice: choice,
  stock_use_qty: use,
})
const check = (available: number, qty: number, product_code = 'HH1') =>
  ({ product_code, qty, available, shortage: Math.max(qty - available, 0) }) as StockCheckRow

describe('stock quantities of a line', () => {
  it('never takes more than the ordered quantity and ignores a leftover number when not using stock', () => {
    expect(stockUseOf(line(50, SC.USE_STOCK, 80))).toBe(50)
    expect(stockUseOf(line(50, SC.PRODUCE_ALL, 30))).toBe(0)
    expect(stockUseOf(line(50, SC.USE_STOCK, -5))).toBe(0)
    expect(toProduceOf(line(0.3, SC.USE_STOCK, 0.1))).toBe(0.2)
  })

  it('asks for a choice only when there is stock left and nothing was chosen', () => {
    expect(needsStockChoice(line(10), check(5, 10))).toBe(true)
    expect(needsStockChoice(line(10), check(0, 10))).toBe(false)
    expect(needsStockChoice(line(10, SC.PRODUCE_ALL), check(5, 10))).toBe(false)
    expect(needsStockChoice(line(10), undefined)).toBe(false)
  })

  it('labels the stock column by what will happen to the line', () => {
    expect(describeLineStock(line(10), check(0, 10))?.label).toBe('Hết tồn')
    expect(describeLineStock(line(10), check(4, 10))?.label).toBe('Còn 4, thiếu 6')
    expect(describeLineStock(line(10, SC.USE_STOCK, 4), check(4, 10))?.label).toBe('Dùng tồn 4, SX 6')
    expect(describeLineStock(line(10, SC.USE_STOCK, 10), undefined)?.label).toBe('Dùng tồn 10')
    expect(describeLineStock(line(0), check(4, 0))).toBeNull()
  })
})

describe('alignStockChecks', () => {
  it('skips blank lines and drops a stale answer for a code that was just changed', () => {
    const a = check(1, 1, 'A')
    const b = check(2, 1, 'B')
    const codes = (...list: string[]) => list.map((product_code) => ({ product_code }))
    expect(alignStockChecks(codes('', 'A', '', 'B'), [a, b])).toEqual([undefined, a, undefined, b])
    expect(alignStockChecks(codes('C', 'B'), [a, b])).toEqual([undefined, b])
    expect(alignStockChecks(codes('A'), undefined)).toEqual([undefined])
  })
})

describe('order level notice', () => {
  it('adds up shortages of the same code and stays silent until every line is checked', () => {
    const lines = [line(70), line(70), line(5, SC.UNDECIDED, 0, 'HH2')]
    expect(describeOrderStock(summarizeOrderStock(lines, [check(100, 70), undefined, undefined]))).toBeNull()
    const summary = summarizeOrderStock(lines, [check(100, 70), check(30, 70), check(0, 5, 'HH2')])
    expect(summary.shortages).toEqual([
      { product_code: 'HH1', missing: 40 },
      { product_code: 'HH2', missing: 5 },
    ])
    expect(describeOrderStock(summary)?.title).toBe('Hàng không đủ tồn kho')
  })

  it('says nothing once a fully stocked order has its choice', () => {
    expect(describeOrderStock(summarizeOrderStock([line(10)], [check(50, 10)]))?.title).toBe('Kho đang đủ hàng cho đơn này')
    expect(describeOrderStock(summarizeOrderStock([line(10, SC.USE_STOCK, 10)], [check(50, 10)]))).toBeNull()
  })

  it('takes what each line can get and sends the rest to production', () => {
    const next = takeAllStock([line(70), line(70), line(5, SC.UNDECIDED, 0, 'HH2')], [check(100, 70), check(30, 70), check(0, 5, 'HH2')])
    expect(next.map((ln) => [ln.stock_choice, ln.stock_use_qty])).toEqual([
      [SC.USE_STOCK, 70],
      [SC.USE_STOCK, 30],
      [SC.PRODUCE_ALL, 0],
    ])
  })
})

describe('sending an approved order', () => {
  const order = (over: Partial<SalesOrder>) =>
    ({ status: S.APPROVED, production_request_status: PR.NOT_SENT, stock_plan: null, lines: [], ...over }) as SalesOrder

  it('names the button after what is really sent', () => {
    expect(planSend(order({ lines: [line(10)] as never }))?.label).toBe('Gửi yêu cầu sản xuất')
    expect(planSend(order({ lines: [line(10, SC.USE_STOCK, 10)] as never }))?.label).toBe('Gửi duyệt dùng tồn kho')
    expect(planSend(order({ lines: [line(10, SC.USE_STOCK, 4)] as never }))?.label).toBe('Gửi sản xuất và dùng tồn')
  })

  it('hides it when everything was sent or the plan came back', () => {
    const full = [line(10, SC.USE_STOCK, 10)] as never
    expect(planSend(order({ lines: full, stock_plan: { status: SP.PENDING } as never }))).toBeNull()
    expect(planSend(order({ lines: [line(10)] as never, stock_plan: { status: SP.RETURNED } as never }))).toBeNull()
    expect(planSend(order({ status: S.PENDING, lines: full }))).toBeNull()
  })

  it('allows choosing again only before sending or after a return', () => {
    expect(canRechooseStock(order({}))).toBe(true)
    expect(canRechooseStock(order({ stock_plan: { status: SP.APPROVED } as never }))).toBe(false)
    expect(canRechooseStock(order({ production_request_status: PR.CONFIRMED, stock_plan: { status: SP.RETURNED } as never }))).toBe(true)
    expect(canRechooseStock(order({ production_request_status: PR.CONFIRMED }))).toBe(false)
  })
})
