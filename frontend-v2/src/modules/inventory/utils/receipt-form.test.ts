import { describe, expect, it } from 'vitest'

import { STOCK_DOC_STATUS_CODE } from '@/shared/constants/statuses'

import type { ReceivingDelivery, ReceivingItem, ReceivingReceipt, ReceivingWarehouse } from '../types/receiving'
import {
  buildReceiptPayload,
  defaultQtyOf,
  defaultWarehouseCode,
  lastReceiptWarehouseCode,
  findDefectSibling,
  findWarehouse,
  NEW_DELIVERY,
  pickDefaultDeliveryKey,
  qcResultError,
  qcResultLength,
  receiptWarnings,
  resolveUnitNeed,
  validateReceipt,
  type ReceiptFormValues,
} from './receipt-form'

function delivery(over: Partial<ReceivingDelivery> = {}): ReceivingDelivery {
  return {
    id: 11,
    delivery_no: 1,
    created_source: 1,
    created_source_label: 'Kế hoạch',
    warehouse_code: 'GCBD',
    effective_warehouse_code: 'GCBD',
    ship_qty: 100,
    po_unit: 'Thùng',
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    received_qty: 0,
    receipt_count: 0,
    receipts: [],
    po_received_qty: 0,
    stock_qty: 0,
    pending_qty: 0,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [],
    is_mismatch: false,
    can_write: true,
    write_reasons: [],
    can_delete: false,
    ...over,
  }
}

function item(over: Partial<ReceivingItem> = {}): ReceivingItem {
  return {
    id: 7,
    product_code: 'VT001',
    product_name: 'Hộp giấy',
    brand_name: 'Dùng chung',
    unit: 'Thùng',
    warehouse_code: 'GCBD',
    qty_order: 100,
    qty_received: 0,
    qty_remaining: 100,
    is_not_ordered: false,
    can_write: true,
    write_reasons: [],
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    deliveries: [delivery()],
    ...over,
  }
}

const WAREHOUSES: ReceivingWarehouse[] = [
  { id: 1, code: 'GCBD-LOI', name: 'GC Bình Dương lỗi', is_defect: true, parent_id: 9, uses_stock_ledger: true },
  { id: 2, code: 'GCBD', name: 'GC Bình Dương', is_defect: false, parent_id: 9, uses_stock_ledger: true },
  { id: 3, code: 'KHOHN', name: 'Kho Hà Nội', is_defect: false, parent_id: null, uses_stock_ledger: false },
]

function values(over: Partial<ReceiptFormValues> = {}): ReceiptFormValues {
  return { deliveryKey: '11', warehouseCode: 'GCBD', qty: 60, factor: 0, receiptDate: '2026-12-10', qcResult: '', ...over }
}

const SAME_UNIT = { poUnit: 'Thùng', stockUnit: 'Thùng', needsFactor: false, suggestedFactor: null }

describe('pickDefaultDeliveryKey', () => {
  it('picks the first planned delivery that still lacks goods, skipping full and unwritable ones', () => {
    const it7 = item({
      deliveries: [
        delivery({ id: 1, received_qty: 100 }),
        delivery({ id: 2, can_write: false }),
        delivery({ id: 3, created_source: 2, ship_qty: 0 }),
        delivery({ id: 4, received_qty: 40 }),
      ],
    })
    expect(pickDefaultDeliveryKey(it7)).toBe('4')
  })

  it('falls back to an unplanned receipt when every planned delivery is full or there is none', () => {
    expect(pickDefaultDeliveryKey(item({ deliveries: [] }))).toBe(NEW_DELIVERY)
    expect(pickDefaultDeliveryKey(item({ deliveries: [delivery({ received_qty: 120 })] }))).toBe(NEW_DELIVERY)
  })
})

describe('defaultQtyOf', () => {
  it('never proposes a negative quantity when a delivery was over-received', () => {
    expect(defaultQtyOf(item(), delivery({ received_qty: 130 }))).toBe(0)
    expect(defaultQtyOf(item({ qty_remaining: -5 }), null)).toBe(0)
  })

  it('proposes what is still missing on the delivery', () => {
    expect(defaultQtyOf(item(), delivery({ received_qty: 60 }))).toBe(40)
  })
})

/** Một lần nhận đã ghi của dòng (để thử kho mặc định theo lần nhận gần nhất). */
function receipt(code: string, date: string, id: number, status: number = STOCK_DOC_STATUS_CODE.POSTED): ReceivingReceipt {
  return {
    doc_id: id,
    doc_no: `PN${id}`,
    doc_date: date,
    status,
    qty: 1,
    warehouse_code: code,
    warehouse_name: code,
    is_defect: false,
    source: 1,
    source_label: '',
    kind: 'NHAP_MUA',
    created_by_name: '',
    can_cancel: false,
  }
}

describe('warehouse defaults', () => {
  it('never defaults into the defect warehouse even when the delivery points there', () => {
    const d = delivery({ effective_warehouse_code: 'GCBD-LOI' })
    expect(defaultWarehouseCode(item(), d, WAREHOUSES)).toBe('GCBD')
  })

  it('defaults to where this PO line was last received, over the line warehouse (L11)', () => {
    //  Chạy lại 15/12: lần giao 1 nhận vào Kho Lab › Chờ kiểm, lần nhận mới vẫn mặc định kho của dòng.
    const first = delivery({ id: 1, effective_warehouse_code: 'GCBD', receipts: [receipt('KHOHN', '2026-12-10', 5)] })
    const second = delivery({ id: 2, effective_warehouse_code: 'GCBD', receipts: [] })
    const line = item({ warehouse_code: 'GCBD', deliveries: [first, second] })
    expect(defaultWarehouseCode(line, second, WAREHOUSES)).toBe('KHOHN')
    expect(defaultWarehouseCode(line, null, WAREHOUSES)).toBe('KHOHN')
  })

  it('skips cancelled receipts and a previous warehouse this keeper cannot pick', () => {
    const next = delivery({ id: 2, effective_warehouse_code: 'GCBD', receipts: [] })
    const elsewhere = delivery({ id: 1, receipts: [receipt('KHO-KHAC', '2026-12-10', 5)] })
    expect(defaultWarehouseCode(item({ deliveries: [elsewhere, next] }), next, WAREHOUSES)).toBe('GCBD')
    const cancelledOnly = delivery({ id: 1, receipts: [receipt('KHOHN', '2026-12-11', 6, STOCK_DOC_STATUS_CODE.CANCELLED)] })
    expect(lastReceiptWarehouseCode(item({ deliveries: [cancelledOnly] }))).toBeNull()
    //  Hai lần cùng ngày: lấy phiếu sau.
    const twice = delivery({ id: 1, receipts: [receipt('GCBD', '2026-12-12', 7), receipt('KHOHN', '2026-12-12', 8)] })
    expect(lastReceiptWarehouseCode(item({ deliveries: [twice] }))).toBe('KHOHN')
  })

  it('suggests the defect warehouse under the same group, and nothing for a standalone warehouse', () => {
    expect(findDefectSibling('GCBD', WAREHOUSES)?.code).toBe('GCBD-LOI')
    expect(findDefectSibling('KHOHN', WAREHOUSES)).toBeNull()
    expect(findDefectSibling('GCBD-LOI', WAREHOUSES)).toBeNull()
    expect(findDefectSibling('', [])).toBeNull()
  })
})

describe('resolveUnitNeed (doc Kho 03 section 8.5)', () => {
  const cartonPlan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: 24 }
  const carton = item({
    unit: 'Thùng',
    unit_plan: cartonPlan,
    deliveries: [delivery({ unit_plan: cartonPlan })],
  })

  it('asks for a factor when the server says the delivery unit differs, on a ledger warehouse', () => {
    const need = resolveUnitNeed(carton, carton.deliveries[0], WAREHOUSES[1])
    expect(need).toMatchObject({ poUnit: 'Thùng', stockUnit: 'Cái', needsFactor: true, suggestedFactor: 24 })
  })

  it('does not ask on a warehouse without ledger even when units differ', () => {
    expect(resolveUnitNeed(carton, carton.deliveries[0], WAREHOUSES[2]).needsFactor).toBe(false)
    expect(resolveUnitNeed(carton, carton.deliveries[0], undefined).needsFactor).toBe(false)
  })

  it('trusts the server when it says no factor, e.g. product without stock unit or same unit in other case', () => {
    const noStockUnit = item({ unit_plan: { po_unit: 'Thùng', stock_unit: '', needs_factor: false, suggested_factor: null } })
    expect(resolveUnitNeed(noStockUnit, null, WAREHOUSES[1]).needsFactor).toBe(false)
  })

  it('reads the plan of the delivery itself (shipping unit), not the line plan', () => {
    //  Dòng tính theo Thùng (gợi ý 24) nhưng lần giao chở theo Kiện: gợi ý phải là của Kiện, không phải 24.
    const bale = delivery({ po_unit: 'Kiện', unit_plan: { po_unit: 'Kiện', stock_unit: 'Cái', needs_factor: true, suggested_factor: 6 } })
    const need = resolveUnitNeed(carton, bale, WAREHOUSES[1])
    expect(need).toMatchObject({ poUnit: 'Kiện', needsFactor: true, suggestedFactor: 6 })
    const noHistory = delivery({ po_unit: 'Kiện', unit_plan: { po_unit: 'Kiện', stock_unit: 'Cái', needs_factor: true, suggested_factor: null } })
    expect(resolveUnitNeed(carton, noHistory, WAREHOUSES[1]).suggestedFactor).toBeNull()
  })

  it('uses the line plan for an unplanned receipt that has no delivery yet', () => {
    expect(resolveUnitNeed(carton, null, WAREHOUSES[1])).toMatchObject({ poUnit: 'Thùng', needsFactor: true, suggestedFactor: 24 })
  })
})

describe('findWarehouse', () => {
  it('looks through every list in order, trims the code, and returns nothing for blank', () => {
    const other = [{ ...WAREHOUSES[2], code: 'KHOSG', id: 8 }]
    expect(findWarehouse(' KHOSG ', WAREHOUSES, other)?.id).toBe(8)
    expect(findWarehouse('GCBD', WAREHOUSES, other)?.id).toBe(2)
    expect(findWarehouse('', WAREHOUSES)).toBeUndefined()
    expect(findWarehouse(null, undefined, [])).toBeUndefined()
  })
})

describe('validateReceipt', () => {
  it('blocks zero or negative quantity, future date, and a warehouse outside my list', () => {
    expect(validateReceipt(values({ qty: 0 }), SAME_UNIT, WAREHOUSES, '2026-12-10')).toContain('Số lượng nhận phải lớn hơn 0')
    expect(validateReceipt(values({ qty: -3 }), SAME_UNIT, WAREHOUSES, '2026-12-10')).toContain('Số lượng nhận phải lớn hơn 0')
    expect(validateReceipt(values({ receiptDate: '2026-12-11' }), SAME_UNIT, WAREHOUSES, '2026-12-10')).toContain(
      'Ngày nhận không được ở tương lai',
    )
    expect(validateReceipt(values({ warehouseCode: 'KHAC' }), SAME_UNIT, WAREHOUSES, '2026-12-10')).toHaveLength(1)
    expect(validateReceipt(values({ receiptDate: '' }), SAME_UNIT, WAREHOUSES, '2026-12-10')).toContain('Chọn ngày nhận')
  })

  it('requires a positive factor only when units differ', () => {
    const need = { poUnit: 'Thùng', stockUnit: 'Cái', needsFactor: true, suggestedFactor: null }
    expect(validateReceipt(values({ factor: 0 }), need, WAREHOUSES, '2026-12-10')).toEqual([
      'Nhập hệ số: 1 Thùng bằng bao nhiêu Cái',
    ])
    expect(validateReceipt(values({ factor: 24 }), need, WAREHOUSES, '2026-12-10')).toEqual([])
    expect(validateReceipt(values({ factor: 0 }), SAME_UNIT, WAREHOUSES, '2026-12-10')).toEqual([])
  })
})

describe('receiptWarnings', () => {
  it('warns, never blocks, on over-receipt and on lines not yet ordered', () => {
    const warnings = receiptWarnings(item({ qty_received: 90, is_not_ordered: true }), 20)
    expect(warnings).toHaveLength(2)
    expect(receiptWarnings(item({ qty_received: 40 }), 60)).toEqual([])
  })
})

describe('buildReceiptPayload', () => {
  it('sends no factor when units match and no qc result when the box is blank', () => {
    const payload = buildReceiptPayload(item(), values({ qcResult: '   ', factor: 24 }), SAME_UNIT)
    expect(payload).toEqual({
      delivery_id: 11,
      po_item_id: 7,
      warehouse_code: 'GCBD',
      qty: 60,
      receipt_date: '2026-12-10',
    })
  })

  it('sends delivery_id null for an unplanned receipt and the factor when asked', () => {
    const need = { poUnit: 'Thùng', stockUnit: 'Cái', needsFactor: true, suggestedFactor: null }
    const payload = buildReceiptPayload(item(), values({ deliveryKey: NEW_DELIVERY, factor: 24, qcResult: 'Đạt' }), need)
    expect(payload).toMatchObject({ delivery_id: null, entry_factor: 24, qc_result: 'Đạt' })
  })

  it('never carries any price field', () => {
    const payload = buildReceiptPayload(item(), values(), SAME_UNIT)
    expect(Object.keys(payload).some((key) => /price|cost|amount|value/.test(key))).toBe(false)
  })
})

describe('qc result length (L10)', () => {
  it('blocks a long note at the field instead of silently cutting it', () => {
    //  Chạy lại 15/12: gõ câu dài, ô giữ THU NGHIEP VU 15/12 rồi gửi, không ai biết phần sau mất.
    const long = 'THU NGHIEP VU 15/12 hang du'
    expect(qcResultError(long)).toBe(`Kết quả kiểm tối đa 20 ký tự (đang ${long.length}); ghi ngắn lại`)
    expect(validateReceipt(values({ qcResult: long }), SAME_UNIT, WAREHOUSES, '2026-12-15')).toContain(qcResultError(long))
  })

  it('accepts exactly the limit, counts Vietnamese letters once even when typed decomposed, and ignores outer spaces', () => {
    expect(qcResultError('a'.repeat(20))).toBeNull()
    expect(qcResultError('a'.repeat(21))).not.toBeNull()
    //  *ệ* gõ kiểu tổ hợp là ba điểm mã; máy chủ nhận bản đã chuẩn hóa nên chỉ tính một.
    expect(qcResultLength('e\u0323\u0302')).toBe(1)
    expect(qcResultError(`  ${'b'.repeat(20)}  `)).toBeNull()
    expect(qcResultError('')).toBeNull()
  })
})
