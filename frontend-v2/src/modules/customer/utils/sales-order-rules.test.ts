import { describe, expect, it } from 'vitest'

import { PRODUCTION_REQUEST_STATUS_CODE as PR, SALES_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import {
  canCancelOrder,
  canRequestProduction,
  canWithdrawProduction,
  computeLineAmount,
  describeApproverLimit,
  exceedsApproverLimit,
  isOrderEditable,
  roundHalfUp2,
  sumLineAmounts,
  sumPreviewLines,
  describeLineProgress,
  priceBeforeVat,
  sumLineMoney,
} from './sales-order-rules'

const line = (qty: number, unit_price: number, discount_pct = 0, vat_pct = 0) => ({ qty, unit_price, discount_pct, vat_pct })

describe('computeLineAmount', () => {
  it('matches the server formula: 100 x 50.000, 10 % discount, 8 % VAT gives 4.860.000', () => {
    expect(computeLineAmount(line(100, 50_000, 10, 8))).toEqual({
      gross: 5_000_000,
      discount: 500_000,
      vat: 360_000,
      amount: 4_860_000,
    })
  })

  it('charges VAT on the amount AFTER discount, not on the gross', () => {
    //  Tính thuế trên tổng trước chiết khấu sẽ ra 4.900.000 — lệch 40.000 so với máy chủ.
    expect(computeLineAmount(line(100, 50_000, 10, 8)).amount).not.toBe(4_900_000)
  })

  it('rounds half up to the cent like Decimal ROUND_HALF_UP (0,005 -> 0,01, 1,005 -> 1,01)', () => {
    expect(computeLineAmount(line(1, 0.005)).amount).toBe(0.01)
    expect(roundHalfUp2(1.005)).toBe(1.01)
    expect(roundHalfUp2(2.675)).toBe(2.68)
    expect(roundHalfUp2(-1.005)).toBe(-1.01)
  })

  it('treats empty, negative and non-numeric input as zero instead of leaking NaN into the total', () => {
    expect(computeLineAmount(line(Number.NaN, 50_000)).amount).toBe(0)
    expect(computeLineAmount(line(-5, 50_000)).amount).toBe(0)
    expect(computeLineAmount(line(5, -1)).amount).toBe(0)
    expect(computeLineAmount({ qty: '' as unknown as number, unit_price: 10, discount_pct: 0, vat_pct: 0 }).amount).toBe(0)
  })

  it('caps the discount at 100 % so a typo can never make a line negative', () => {
    expect(computeLineAmount(line(2, 1_000, 150, 10)).amount).toBe(0)
  })

  it('keeps big orders exact to the đồng', () => {
    expect(computeLineAmount(line(1_000_000, 123_456.789, 0, 10)).amount).toBe(135_802_467_900)
  })
})

describe('sumLineAmounts', () => {
  it('adds only lines that have a product code (an empty trailing row is not part of the order)', () => {
    const rows = [
      { product_code: 'TP001', ...line(100, 50_000, 10, 8) },
      { product_code: '', ...line(999, 999) },
    ]
    expect(sumLineAmounts(rows)).toBe(4_860_000)
  })

  it('is zero for an order without lines', () => {
    expect(sumLineAmounts([])).toBe(0)
  })
})

describe('sumPreviewLines', () => {
  it('totals the goods panel without float noise and survives missing numbers', () => {
    const rows = [
      { qty: 0.1, amount: 100.1 },
      { qty: 0.2, amount: 200.2 },
      { qty: Number.NaN, amount: Number.NaN },
    ]
    expect(sumPreviewLines(rows)).toEqual({ qty: 0.3, amount: 300.3 })
    expect(sumPreviewLines([])).toEqual({ qty: 0, amount: 0 })
  })
})

describe('approver limit', () => {
  it('says unlimited when the approver has no limit row (null), but shows a zero limit as a real limit', () => {
    expect(describeApproverLimit(null)).toBe('Không giới hạn')
    expect(describeApproverLimit(undefined)).toBe('Không giới hạn')
    expect(describeApproverLimit(50_000_000)).toBe('Hạn mức 50.000.000')
    expect(describeApproverLimit(0)).toBe('Hạn mức 0')
  })

  it('flags an order strictly above the limit, never when unlimited', () => {
    expect(exceedsApproverLimit(50_000_001, 50_000_000)).toBe(true)
    expect(exceedsApproverLimit(50_000_000, 50_000_000)).toBe(false)
    expect(exceedsApproverLimit(1, 0)).toBe(true)
    expect(exceedsApproverLimit(9e14, null)).toBe(false)
  })
})

describe('order state rules', () => {
  it('lets only draft and returned orders (and new ones) be edited', () => {
    expect(isOrderEditable(undefined)).toBe(true)
    expect(isOrderEditable(S.DRAFT)).toBe(true)
    expect(isOrderEditable(S.RETURNED)).toBe(true)
    for (const st of [S.PENDING, S.APPROVED, S.IN_PROGRESS, S.COMPLETED, S.CANCELLED]) {
      expect(isOrderEditable(st), String(st)).toBe(false)
    }
  })

  it('sends to production only approved orders not already sitting with production', () => {
    expect(canRequestProduction({ status: S.APPROVED, production_request_status: PR.NOT_SENT })).toBe(true)
    expect(canRequestProduction({ status: S.APPROVED, production_request_status: PR.REJECTED })).toBe(true)
    expect(canRequestProduction({ status: S.APPROVED, production_request_status: PR.UNCONFIRMED })).toBe(false)
    expect(canRequestProduction({ status: S.PENDING, production_request_status: PR.NOT_SENT })).toBe(false)
    expect(canRequestProduction({ status: S.DRAFT, production_request_status: PR.NOT_SENT })).toBe(false)
  })

  it('withdraws only while production has not confirmed', () => {
    expect(canWithdrawProduction({ production_request_status: PR.UNCONFIRMED })).toBe(true)
    expect(canWithdrawProduction({ production_request_status: PR.CONFIRMED })).toBe(false)
    expect(canWithdrawProduction({ production_request_status: PR.NOT_SENT })).toBe(false)
  })

  it('refuses to cancel an order that production holds, or one already closed', () => {
    expect(canCancelOrder({ status: S.APPROVED, production_request_status: PR.NOT_SENT })).toBe(true)
    expect(canCancelOrder({ status: S.IN_PROGRESS, production_request_status: PR.CONFIRMED })).toBe(false)
    expect(canCancelOrder({ status: S.APPROVED, production_request_status: PR.UNCONFIRMED })).toBe(false)
    expect(canCancelOrder({ status: S.CANCELLED, production_request_status: PR.NOT_SENT })).toBe(false)
    expect(canCancelOrder({ status: S.COMPLETED, production_request_status: PR.NOT_SENT })).toBe(false)
  })
})

describe('sumLineMoney', () => {
  it('splits order value before tax, tax and total, skipping lines without a product', () => {
    const lines = [
      { product_code: 'HH1', qty: 10, unit_price: 100_000, discount_pct: 10, vat_pct: 5 },
      { product_code: 'HH2', qty: 2, unit_price: 50_000, discount_pct: 0, vat_pct: 0 },
      { product_code: '', qty: 99, unit_price: 99, discount_pct: 0, vat_pct: 0 },
    ]
    expect(sumLineMoney(lines)).toEqual({ subtotal: 1_000_000, vat: 45_000, total: 1_045_000 })
    expect(sumLineMoney([])).toEqual({ subtotal: 0, vat: 0, total: 0 })
  })
})

describe('priceBeforeVat', () => {
  it('turns the price typed with VAT back into the price before VAT', () => {
    expect(priceBeforeVat(105_000, 5)).toBe(100_000)
    expect(priceBeforeVat(245_000.07, 5)).toBe(233_333.4)
    expect(priceBeforeVat(50_000, 0)).toBe(50_000)
    expect(priceBeforeVat(-1, 8)).toBe(0)
  })
})

describe('describeLineProgress', () => {
  const batches = (ready: number, received: number) => [{ ready_qty: ready, received_qty: received }]
  it('walks from not sent to fully received', () => {
    expect(describeLineProgress({ qty: 100 }, false).label).toBe('Chưa gửi SX')
    expect(describeLineProgress({ qty: 100, batches: [] }, true).label).toBe('Đang sản xuất')
    expect(describeLineProgress({ qty: 100, batches: batches(60, 0) }, true).label).toBe('Đã sẵn kho NCC')
    expect(describeLineProgress({ qty: 100, batches: batches(100, 60) }, true).label).toBe('Đang nhận hàng')
    expect(describeLineProgress({ qty: 100, batches: batches(101, 101) }, true)).toEqual({ label: 'Đã nhận đủ', tone: 'done' })
  })

  it('a line with zero quantity is never counted as fully received', () => {
    expect(describeLineProgress({ qty: 0, batches: batches(0, 0) }, false).label).toBe('Chưa gửi SX')
  })
})
