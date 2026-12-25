import { describe, expect, it } from 'vitest'

import { STOCK_DOC_STATUS_CODE } from '@/shared/constants/statuses'

import type { ReceivingDelivery, ReceivingItem, ReceivingReceipt, ReceivingWarehouse } from '../types/receiving'
import type { ReceiptRouteLine } from '../types/stock-doc'
import {
  applyReceiptRoute,
  buildReceiptPayload,
  defaultQtyOf,
  defaultReceiptTarget,
  defaultWarehouseCode,
  lastPoReceiptWarehouseCode,
  lastReceiptWarehouseCode,
  receivingProgressLabel,
  findDefectSibling,
  findWarehouse,
  NEW_DELIVERY,
  pickDefaultDeliveryKey,
  qcResultError,
  qcResultLength,
  receiptWarnings,
  resolveReceiptTarget,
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
  return { deliveryKey: '11', warehouseCode: 'GCBD', qty: 60, factor: 0, receiptDate: '2026-12-10', qcResult: '', condition: 1, ...over }
}

const SAME_UNIT = { poUnit: 'Thùng', stockUnit: 'Thùng', needsFactor: false, suggestedFactor: null, autoFactor: null }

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

  it('takes the remaining quantity of the server for a delivery shipped by bale: 3 Kiện is not 3 Cái', () => {
    const bale = delivery({ ship_qty: 3, ship_unit: 'Kiện', received_qty: 5, remaining_qty: 295 })
    expect(defaultQtyOf(item(), bale)).toBe(295)
    expect(pickDefaultDeliveryKey(item({ deliveries: [bale] }))).toBe('11')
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

  it('converts Kg to Gram by itself: no question, only the factor to show what the ledger records', () => {
    const plan = { po_unit: 'Kg', stock_unit: 'Gram', needs_factor: false, auto_factor: 1000, suggested_factor: null }
    const powder = item({ unit: 'Kg', unit_plan: plan, deliveries: [delivery({ po_unit: 'Kg', unit_plan: plan })] })
    const need = resolveUnitNeed(powder, powder.deliveries[0], WAREHOUSES[1])
    expect(need).toMatchObject({ poUnit: 'Kg', stockUnit: 'Gram', needsFactor: false, autoFactor: 1000 })
    expect(buildReceiptPayload(powder, values(), need)).not.toHaveProperty('entry_factor')
    expect(resolveUnitNeed(powder, powder.deliveries[0], WAREHOUSES[2]).autoFactor).toBeNull()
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
    const need = { poUnit: 'Thùng', stockUnit: 'Cái', needsFactor: true, suggestedFactor: null, autoFactor: null }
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
    const need = { poUnit: 'Thùng', stockUnit: 'Cái', needsFactor: true, suggestedFactor: null, autoFactor: null }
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
    expect(qcResultError(long)).toBe(`Kiểm lúc giao tối đa 20 ký tự (đang ${long.length}); ghi ngắn lại`)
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

// ── Plan 261216: ô Kho nhận là kho vật lý, máy xếp kho con theo ô Tình trạng ──────────────────────────────────────────

function sub(over: Partial<ReceivingWarehouse>): ReceivingWarehouse {
  return { id: 0, code: '', name: '', is_defect: false, parent_id: 50, parent_name: 'Dego Cần Thơ', uses_stock_ledger: true, ...over }
}

const SITE: ReceivingWarehouse = {
  id: 50,
  code: 'DCT',
  name: 'Dego Cần Thơ',
  is_defect: false,
  parent_id: 1,
  uses_stock_ledger: true,
  is_site: true,
  sub_kind: 0,
  subs: [
    sub({ id: 51, code: 'DCT-NL', name: 'Nguyên liệu', sub_kind: 1 }),
    sub({ id: 52, code: 'DCT-BB', name: 'Bao bì', sub_kind: 1 }),
    sub({ id: 53, code: 'DCT-CK', name: 'Chờ kiểm', sub_kind: 2, uses_stock_ledger: false }),
    sub({ id: 54, code: 'DCT-LOI', name: 'Lỗi', sub_kind: 3, is_defect: true }),
  ],
}

describe('resolveReceiptTarget', () => {
  it('sends defect goods to the first defect sub and reads the ledger flag of that sub, not of the site', () => {
    const target = resolveReceiptTarget(SITE, 2)
    expect(target.sub?.code).toBe('DCT-LOI')
    expect(target.error).toBeNull()
    expect(target.ledgerWarehouse?.code).toBe('DCT-LOI')
  })

  it('routes recovered goods like pending QC, matching the server (receipt_route_kind)', () => {
    expect(resolveReceiptTarget(SITE, 3).sub?.code).toBe('DCT-CK')
    //  Kho con Chờ kiểm chưa bật sổ: câu *chưa dùng sổ kho* và hệ số theo kho con này, dù kho vật lý báo có sổ.
    expect(resolveReceiptTarget(SITE, 4).ledgerWarehouse?.uses_stock_ledger).toBe(false)
  })

  it('does not guess between several usable subs: the server picks by product group when recording', () => {
    const target = resolveReceiptTarget(SITE, 1)
    expect(target.sub).toBeNull()
    expect(target.choices.map((w) => w.name)).toEqual(['Nguyên liệu', 'Bao bì'])
    expect(target.error).toBeNull()
  })

  it('reports a missing sub kind instead of letting the server answer 400 after submit', () => {
    const noDefect = { ...SITE, subs: SITE.subs?.filter((w) => w.sub_kind !== 3) }
    const target = resolveReceiptTarget(noDefect, 2)
    expect(target.sub).toBeNull()
    expect(target.error).toContain('Dego Cần Thơ chưa có ngăn Lỗi')
    expect(validateReceipt(values({ warehouseCode: 'DCT' }), SAME_UNIT, [noDefect], '2026-12-16', target.error)).toContain(
      target.error,
    )
  })

  it('treats a site with no subs at all as missing a usable sub', () => {
    expect(resolveReceiptTarget({ ...SITE, subs: [] }, 1).error).toContain('chưa có ngăn Dùng được')
    expect(resolveReceiptTarget({ ...SITE, subs: undefined }, 1).error).toContain('chưa có ngăn Dùng được')
  })

  it('leaves legacy warehouses (not yet split into three levels) as they are', () => {
    const target = resolveReceiptTarget(WAREHOUSES[1], 2)
    expect(target).toEqual({ sub: null, choices: [], error: null, ledgerWarehouse: WAREHOUSES[1] })
    expect(resolveReceiptTarget(undefined, 1).ledgerWarehouse).toBeUndefined()
  })
})

describe('defaultReceiptTarget', () => {
  //  bao-CR-810 rút gọn kho con: Chờ kiểm bỏ khỏi ô tình trạng, lần nhận trước vào ngăn Chờ kiểm cũ thì lần này Dùng được.
  it('maps the sub code of an old pending-QC receipt back to its site with the usable condition', () => {
    const receipt = { doc_id: 1, doc_no: 'PN1', doc_date: '2026-12-10', status: 2, qty: 5, warehouse_code: 'DCT-CK' } as ReceivingReceipt
    const it7 = item({ deliveries: [delivery({ receipts: [receipt], effective_warehouse_code: 'DCT-NL' })] })
    expect(defaultReceiptTarget(it7, it7.deliveries[0], [SITE])).toEqual({ warehouseCode: 'DCT', condition: 1 })
  })

  it('never defaults to defect: a last receipt into the defect sub falls through to the delivery warehouse', () => {
    const receipt = { doc_id: 1, doc_no: 'PN1', doc_date: '2026-12-10', status: 2, qty: 5, warehouse_code: 'DCT-LOI' } as ReceivingReceipt
    const it7 = item({ deliveries: [delivery({ receipts: [receipt], effective_warehouse_code: 'DCT-BB' })] })
    expect(defaultReceiptTarget(it7, it7.deliveries[0], [SITE])).toEqual({ warehouseCode: 'DCT', condition: 1 })
  })

  //  Demo dev 21/12: ĐMH ghi *Kho nhà máy Dego Organic* (không phải kho vật lý) thì ô tự chọn kho đầu danh sách (ADU).
  it('leaves the warehouse empty and names the PO warehouse when the PO points to a warehouse that cannot be picked', () => {
    const it7 = item({ warehouse_code: 'KHAC', deliveries: [delivery({ effective_warehouse_code: 'KHAC', effective_warehouse_name: 'Kho nhà máy' })] })
    expect(defaultReceiptTarget(it7, it7.deliveries[0], [SITE])).toEqual({ warehouseCode: '', condition: 1, unmatchedName: 'Kho nhà máy' })
    expect(defaultReceiptTarget(it7, null, [])).toEqual({ warehouseCode: '', condition: 1, unmatchedName: 'KHAC' })
  })

  it('fills the warehouse chosen last time for another line of the same PO', () => {
    const it7 = item({ warehouse_code: 'KHAC', deliveries: [delivery({ effective_warehouse_code: 'KHAC' })] })
    expect(defaultReceiptTarget(it7, it7.deliveries[0], [SITE], 'DCT-NL')).toEqual({ warehouseCode: 'DCT', condition: 1 })
    //  Kho của chính dòng ĐMH (chọn được) vẫn đứng trước kho của dòng khác.
    expect(defaultReceiptTarget(item({ warehouse_code: 'GCBD', deliveries: [] }), null, WAREHOUSES, 'KHOHN').warehouseCode).toBe('GCBD')
  })

  it('keeps the first non-defect option only when the PO names no warehouse at all', () => {
    const it7 = item({ warehouse_code: null, deliveries: [delivery({ effective_warehouse_code: '' })] })
    expect(defaultReceiptTarget(it7, it7.deliveries[0], [SITE])).toEqual({ warehouseCode: 'DCT', condition: 1 })
  })
})

describe('lastPoReceiptWarehouseCode', () => {
  it('takes the latest receipt across every line of the PO, skipping cancelled ones', () => {
    const lineA = item({ deliveries: [delivery({ id: 1, receipts: [receipt('GCBD', '2026-12-10', 5)] })] })
    const lineB = item({
      deliveries: [delivery({ id: 2, receipts: [receipt('KHOHN', '2026-12-12', 6), receipt('X', '2026-12-13', 7, STOCK_DOC_STATUS_CODE.CANCELLED)] })],
    })
    expect(lastPoReceiptWarehouseCode([lineA, lineB])).toBe('KHOHN')
    expect(lastPoReceiptWarehouseCode([item({ deliveries: [] })])).toBeNull()
  })
})

describe('site receipts', () => {
  it('sends the condition only when the chosen warehouse is a site', () => {
    const it7 = item()
    expect(buildReceiptPayload(it7, values({ warehouseCode: 'DCT', condition: 2 }), SAME_UNIT, true)).toMatchObject({
      warehouse_code: 'DCT',
      condition: 2,
    })
    expect(buildReceiptPayload(it7, values({ condition: 2 }), SAME_UNIT)).not.toHaveProperty('condition')
  })

  it('finds a delivery warehouse code nested under a site, so the qc dialog reads the sub ledger flag', () => {
    expect(findWarehouse('DCT-CK', [SITE])?.uses_stock_ledger).toBe(false)
    expect(findWarehouse('DCT', [SITE])?.is_site).toBe(true)
    expect(findWarehouse('  ', [SITE])).toBeUndefined()
  })

  it('offers no defect-sibling button for a site (the condition field replaces it)', () => {
    expect(findDefectSibling('DCT', [SITE, sub({ id: 54, code: 'DCT-LOI', name: 'Lỗi', sub_kind: 3, is_defect: true, parent_id: 1 })])).toBeNull()
  })

  it('keeps the old defect-sibling button for legacy warehouses', () => {
    expect(findDefectSibling('GCBD', WAREHOUSES)?.code).toBe('GCBD-LOI')
  })

  it('still resolves default codes for old callers', () => {
    expect(defaultWarehouseCode(item({ warehouse_code: 'DCT-NL', deliveries: [] }), null, [SITE])).toBe('DCT')
  })
})

describe('applyReceiptRoute (bao-CR-810: dòng ĐMH mang product_id)', () => {
  const routed = (over: Partial<ReceiptRouteLine> = {}): ReceiptRouteLine => ({
    index: 0,
    product_id: 7,
    warehouse_id: 52,
    warehouse_code: 'DCT-BB',
    warehouse_name: 'Bao bì',
    sub_kind: 1,
    uses_stock_ledger: true,
    error: '',
    ...over,
  })

  it('takes the exact sub the server picked among several usable ones, with the ledger flag the server sent', () => {
    const target = applyReceiptRoute(resolveReceiptTarget(SITE, 1), SITE, routed({ uses_stock_ledger: false }))
    expect(target.sub?.code).toBe('DCT-BB')
    expect(target.choices).toHaveLength(1)
    expect(target.ledgerWarehouse?.uses_stock_ledger).toBe(false)
    expect(target.error).toBeNull()
    expect(target.notice).toBeNull()
  })

  it('builds the sub from the reply when the site list does not carry it, and drops the guess error', () => {
    const bare = { ...SITE, subs: [] }
    const target = applyReceiptRoute(resolveReceiptTarget(bare, 1), bare, routed({ warehouse_id: 99, warehouse_name: 'Kho mới' }))
    expect(target.sub).toMatchObject({ id: 99, name: 'Kho mới', parent_id: SITE.id })
    expect(target.error).toBeNull()
  })

  it('falls back to the guess from subs and shows the failure without blocking when the call fails (403)', () => {
    const guess = resolveReceiptTarget(SITE, 1)
    const target = applyReceiptRoute(guess, SITE, null, 'Kho nhận không thuộc kho bạn được giao')
    expect(target.choices.map((w) => w.name)).toEqual(['Nguyên liệu', 'Bao bì'])
    expect(target.error).toBeNull()
    expect(target.notice).toBe('Kho nhận không thuộc kho bạn được giao')
  })

  it('falls back on a line error and does not repeat a reason the guess already blocks on', () => {
    const noDefect = { ...SITE, subs: SITE.subs?.filter((w) => w.sub_kind !== 3) }
    const guess = resolveReceiptTarget(noDefect, 2)
    const same = applyReceiptRoute(guess, noDefect, routed({ warehouse_id: null, error: guess.error ?? '' }))
    expect(same.error).toBe(guess.error)
    expect(same.notice).toBeNull()
    const other = applyReceiptRoute(guess, noDefect, routed({ warehouse_id: null, error: '' }))
    expect(other.notice).toBe('Máy không xếp được ngăn')
  })

  it('keeps the guess without a note while waiting or without a product id, and leaves legacy warehouses alone', () => {
    expect(applyReceiptRoute(resolveReceiptTarget(SITE, 1), SITE, undefined)).toMatchObject({ sub: null, notice: null })
    const legacy = sub({ id: 2, code: 'GCBD', parent_id: 9 })
    const kept = applyReceiptRoute(resolveReceiptTarget(legacy, 1), legacy, routed(), 'lỗi')
    expect(kept.ledgerWarehouse?.code).toBe('GCBD')
    expect(kept.notice).toBeNull()
  })
})

//  Demo dev 21/12 (N4): dòng đã nhận 3.000 / 3.000 vẫn mang nhãn *Đã đặt hàng*.
describe('receivingProgressLabel', () => {
  it('says Đã nhận đủ once the ordered quantity is in, otherwise keeps the procurement label', () => {
    expect(receivingProgressLabel({ qty_order: 3000, qty_received: 3000, progress_label: 'Đã đặt hàng' })).toBe('Đã nhận đủ')
    expect(receivingProgressLabel({ qty_order: 3000, qty_received: 3100, progress_label: 'Đã đặt hàng' })).toBe('Đã nhận đủ')
    expect(receivingProgressLabel({ qty_order: 3000, qty_received: 2000, progress_label: 'Đã đặt hàng' })).toBe('Đã đặt hàng')
    expect(receivingProgressLabel({ qty_order: 0, qty_received: 0, progress_label: undefined })).toBe('')
  })
})
