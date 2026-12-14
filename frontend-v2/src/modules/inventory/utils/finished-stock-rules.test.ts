import { describe, expect, it } from 'vitest'

import { STOCK_PLAN_STATUS_CODE as SP } from '@/shared/constants/statuses'
import type { FinishedLotInput, StockPlanLine } from '../types/finished-stock'
import {
  buildAllocations,
  deriveStockPlanActions,
  describeDaysLeft,
  describeLot,
  sumAllocated,
  toAllocationDraft,
  validateLotInput,
} from './finished-stock-rules'

const row = (lineId: number, lotId: number, warehouse: string, qty: number) =>
  ({ sales_order_line_id: lineId, lot_id: lotId, warehouse_code: warehouse, qty }) as StockPlanLine

describe('stock plan actions', () => {
  it('lets the coordinator send a plan back even after approving it, but not after the goods left', () => {
    const plan = (status: number, needs_transfer = false) => ({ status, needs_transfer, can_decide: true })
    expect(deriveStockPlanActions(plan(SP.PENDING), true)).toEqual({ decide: true, returnBack: true, transfer: false, issue: false })
    expect(deriveStockPlanActions(plan(SP.APPROVED, true), true)).toEqual({ decide: false, returnBack: true, transfer: true, issue: false })
    expect(deriveStockPlanActions(plan(SP.APPROVED), true)).toEqual({ decide: false, returnBack: true, transfer: false, issue: true })
    expect(deriveStockPlanActions(plan(SP.ISSUED), true)).toEqual({ decide: false, returnBack: false, transfer: false, issue: false })
  })

  it('hides everything from a viewer who can neither decide nor write', () => {
    const view = { status: SP.APPROVED, needs_transfer: false, can_decide: false }
    expect(Object.values(deriveStockPlanActions(view, false)).some(Boolean)).toBe(false)
  })
})

describe('allocation draft', () => {
  it('round-trips lots and warehouses, including a warehouse code holding the separator and goods without a lot', () => {
    const draft = toAllocationDraft([row(7, 3, 'Kho|A', 40), row(7, 0, 'Dego Cần Thơ', 10), row(8, 3, 'Kho|A', 5)])
    expect(sumAllocated(draft[7])).toBe(50)
    expect(buildAllocations(draft, { 7: 'Kho B18' })).toEqual([
      { sales_order_line_id: 7, lot_id: 3, warehouse_code: 'Kho|A', to_warehouse_code: 'Kho B18', qty: 40 },
      { sales_order_line_id: 7, lot_id: 0, warehouse_code: 'Dego Cần Thơ', to_warehouse_code: 'Kho B18', qty: 10 },
      { sales_order_line_id: 8, lot_id: 3, warehouse_code: 'Kho|A', to_warehouse_code: '', qty: 5 },
    ])
  })

  it('drops emptied rows and adds decimals without floating error', () => {
    const draft = { 1: { '3|A': 0.1, '4|A': 0.2, '5|A': 0 } }
    expect(sumAllocated(draft[1])).toBe(0.3)
    expect(buildAllocations(draft, {})).toHaveLength(2)
  })
})

describe('lot wording and validation', () => {
  it('names a lot without a number and counts days around today', () => {
    expect(describeLot({ lot_no: '', lot_id: 0 })).toBe('Chưa khai lô')
    expect(describeLot({ lot_no: '', receipt_code: 'BCH1' })).toBe('BCH1 (chưa có số lô)')
    expect([describeDaysLeft(-3), describeDaysLeft(0), describeDaysLeft(45), describeDaysLeft(null)]).toEqual([
      'quá hạn 3 ngày',
      'hết hạn hôm nay',
      'còn 45 ngày',
      '',
    ])
  })

  it('stops a lot with a blank number, no quantity, or an expiry before production', () => {
    const body = { company_id: 1, warehouse_code: 'K', product_code: 'HH1', lot_no: 'L1', qty: 5, mfg_date: '2026-12-01', expiry_date: '2028-12-01' } as FinishedLotInput
    expect(validateLotInput(body)).toBeNull()
    expect(validateLotInput({ ...body, lot_no: '  ' })).toBe('Nhập số lô')
    expect(validateLotInput({ ...body, qty: 0 })).toBe('Số lượng phải lớn hơn 0')
    expect(validateLotInput({ ...body, expiry_date: '2026-11-30' })).toBe('Hạn sử dụng trước ngày sản xuất')
  })
})
