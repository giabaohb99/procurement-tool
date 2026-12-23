import { describe, expect, it } from 'vitest'

import { STOCK_DOC_TYPE_CODE, STOCK_SOURCE_TYPE_CODE } from '@/shared/constants/statuses'
import type { PoLine, PoLineDelivery } from '../types/po-line'
import {
  allowsPoPick,
  buildPickedLine,
  buildPoHeaderPatch,
  defaultPickQty,
  lockedPoId,
  pickableDeliveries,
  resolvePickUnit,
  suggestedFactor,
  validatePick,
} from './po-line-pick'
import { buildDocPayload, emptyHeader, emptyLine } from './stock-doc-form'

const RECEIPT = STOCK_DOC_TYPE_CODE.RECEIPT
const ISSUE = STOCK_DOC_TYPE_CODE.ISSUE
const UNITS = [
  { id: 1, name: 'Cái' },
  { id: 2, name: 'Thùng' },
]

function delivery(over: Partial<PoLineDelivery> = {}): PoLineDelivery {
  return {
    id: 31,
    delivery_no: 1,
    warehouse_code: 'GCBD',
    effective_warehouse_code: 'GCBD',
    po_unit: 'Thùng',
    ship_qty: 100,
    received_qty: 40,
    created_source: 1,
    created_source_label: 'Kế hoạch',
    ...over,
  }
}

function poLine(over: Partial<PoLine> = {}): PoLine {
  return {
    po_id: 45,
    po_code: 'PO00045',
    supplier_name: 'Bao bì Phương Nam',
    po_item_id: 7,
    product_id: 900,
    product_code: 'VT001',
    product_name: 'Hộp giấy',
    unit: 'Thùng',
    qty_order: 100,
    deliveries: [delivery(), delivery({ id: 32, delivery_no: 2, received_qty: 0, ship_qty: 50 })],
    ...over,
  }
}

describe('allowsPoPick', () => {
  it('opens the picker only for purchase receipt and supplier return', () => {
    expect(allowsPoPick('NHAP_MUA')).toBe(true)
    expect(allowsPoPick('XUAT_TRA')).toBe(true)
    expect(allowsPoPick('NHAP_MUA_NB')).toBe(false)
    expect(allowsPoPick('')).toBe(false)
  })
})

describe('lockedPoId', () => {
  const header = { ...emptyHeader(RECEIPT, '2026-12-12'), source_type: STOCK_SOURCE_TYPE_CODE.PURCHASE_ORDER, source_id: 45 }

  it('locks to the order once a line points at one of its deliveries', () => {
    expect(lockedPoId(header, [emptyLine({ preserved: { source_line_id: 31 } })])).toBe(45)
  })

  it('frees the choice when every linked line was removed, or the source is not an order', () => {
    expect(lockedPoId(header, [emptyLine()])).toBe(0)
    expect(lockedPoId({ ...header, source_type: 0 }, [emptyLine({ preserved: { source_line_id: 31 } })])).toBe(0)
  })
})

describe('deliveries and default quantity', () => {
  it('proposes what is still missing on a receipt, never negative after over-receipt', () => {
    expect(defaultPickQty(delivery(), RECEIPT)).toBe(60)
    expect(defaultPickQty(delivery({ received_qty: 120 }), RECEIPT)).toBe(0)
    expect(defaultPickQty(null, RECEIPT)).toBe(0)
  })

  it('takes the remaining quantity of the server for a delivery shipped by bale', () => {
    expect(defaultPickQty(delivery({ ship_qty: 3, ship_unit: 'Kiện', received_qty: 5, remaining_qty: 295 }), RECEIPT)).toBe(295)
  })

  it('offers only received deliveries for a supplier return, defaulting to the received quantity', () => {
    expect(pickableDeliveries(poLine(), ISSUE).map((d) => d.id)).toEqual([31])
    expect(defaultPickQty(delivery(), ISSUE)).toBe(40)
  })
})

describe('resolvePickUnit (doc Kho 03 section 8.5)', () => {
  it('asks for a factor and finds the entry unit when the PO unit differs from the stock unit', () => {
    expect(resolvePickUnit('Thùng', 'Cái', UNITS)).toMatchObject({ needsFactor: true, entryUnit: { id: 2 } })
  })

  it('compares without case or spaces and never asks when the product has no stock unit', () => {
    expect(resolvePickUnit(' thùng', 'Thùng', UNITS).needsFactor).toBe(false)
    expect(resolvePickUnit('Thùng', '', UNITS).needsFactor).toBe(false)
  })

  it('blocks when the PO unit is not in the unit catalog, since the line could not be converted', () => {
    const plan = resolvePickUnit('Kiện', 'Cái', UNITS)
    expect(plan.entryUnit).toBeNull()
    expect(validatePick(poLine(), plan, { qty: 5, factor: 6 }, 2, false)).toContain(
      'Đơn vị ĐMH Kiện chưa có trong danh mục đơn vị; thêm đơn vị đó trước rồi chọn lại',
    )
  })
})

describe('validatePick', () => {
  const same = resolvePickUnit('Thùng', 'Thùng', UNITS)

  it('blocks zero quantity, a product gone from the catalog, and a new delivery without warehouse', () => {
    expect(validatePick(poLine(), same, { qty: 0, factor: 0 }, 2, false)).toEqual(['Số lượng phải lớn hơn 0'])
    expect(validatePick(poLine({ product_id: null }), same, { qty: 1, factor: 0 }, 2, false)).toHaveLength(1)
    expect(validatePick(poLine(), same, { qty: 1, factor: 0 }, null, true)).toEqual([
      'Chọn kho của phiếu trước khi thêm lần nhận mới',
    ])
  })

  it('requires a positive factor only when units differ', () => {
    const plan = resolvePickUnit('Thùng', 'Cái', UNITS)
    expect(validatePick(poLine(), plan, { qty: 2, factor: 0 }, 2, false)).toEqual(['Nhập hệ số: 1 Thùng bằng bao nhiêu Cái'])
    expect(validatePick(poLine(), plan, { qty: 2, factor: 24 }, 2, false)).toEqual([])
  })
})

describe('Kg to Gram converts by itself', () => {
  it('never asks, records by the PO unit so the received quantity goes back in Kg', () => {
    const plan = resolvePickUnit('Kg', 'Gram', [{ id: 9, name: 'Kg' } as (typeof UNITS)[number]], 1000)
    expect(plan).toMatchObject({ needsFactor: false, autoFactor: 1000 })
    expect(validatePick(poLine(), plan, { qty: 5, factor: 0 }, 2, false)).toEqual([])
    expect(buildPickedLine(poLine(), delivery(), plan, { qty: 5, factor: 0 })).toMatchObject({
      qty: 5000, entry_unit_id: 9, entry_qty: 5, entry_factor: 1000, unit_name: 'Gram',
    })
    //  Danh mục đơn vị không có Kg: ghi thẳng theo đơn vị tồn, máy chủ vẫn đổi ngược được.
    expect(buildPickedLine(poLine(), delivery(), resolvePickUnit('Kg', 'Gram', [], 1000), { qty: 5, factor: 0 })).toMatchObject({
      qty: 5000, entry_unit_id: null,
    })
  })

  it('ignores a common factor when both units are the same', () => {
    expect(resolvePickUnit('Kg', 'kg', UNITS, 1).autoFactor).toBeNull()
  })
})

describe('buildPickedLine', () => {
  it('points the line at the delivery, carries no price, and keeps the quantity in stock unit', () => {
    const line = buildPickedLine(poLine(), delivery(), resolvePickUnit('Thùng', 'Thùng', UNITS), { qty: 60, factor: 0 }, 3)
    expect(line).toMatchObject({ product_id: 900, qty: 60, unit_cost: null, brand_id: 3, entry_unit_id: null })
    expect(line.preserved).toEqual({ source_line_id: 31 })
  })

  it('enters by PO unit with the factor when units differ, so the server can convert back', () => {
    const line = buildPickedLine(poLine(), delivery(), resolvePickUnit('Thùng', 'Cái', UNITS), { qty: 2.5, factor: 24 })
    expect(line).toMatchObject({ qty: 60, entry_unit_id: 2, entry_qty: 2.5, entry_factor: 24, unit_name: 'Cái' })
  })
})

describe('buildPoHeaderPatch', () => {
  it('sets the order as source and keeps a source code the user already typed for the same order', () => {
    const header = emptyHeader(RECEIPT, '2026-12-12')
    expect(buildPoHeaderPatch(header, poLine())).toEqual({ source_type: 1, source_id: 45, source_code: 'PO00045' })
    const same = { ...header, source_type: 1, source_id: 45, source_code: 'PO00045 đợt 2' }
    expect(buildPoHeaderPatch(same, poLine()).source_code).toBe('PO00045 đợt 2')
    const other = { ...header, source_type: 1, source_id: 44, source_code: 'PO00044' }
    expect(buildPoHeaderPatch(other, poLine()).source_code).toBe('PO00045')
  })

  it('fills the supplier only when the document has that field, and never over a choice made for the same order', () => {
    const header = emptyHeader(RECEIPT, '2026-12-12')
    const line = poLine({ supplier_id: 501 })
    expect(buildPoHeaderPatch(header, line)).not.toHaveProperty('partner_id')
    expect(buildPoHeaderPatch(header, line, true).partner_id).toBe(501)
    const chosen = { ...header, source_type: 1, source_id: 45, partner_id: 9 }
    expect(buildPoHeaderPatch(chosen, line, true)).not.toHaveProperty('partner_id')
    //  Đổi sang đơn khác thì NCC đổi theo đơn mới.
    expect(buildPoHeaderPatch({ ...chosen, source_id: 44 }, line, true).partner_id).toBe(501)
    //  NCC của đơn không còn trong danh mục: không xóa NCC người lập đã chọn.
    expect(buildPoHeaderPatch({ ...header, partner_id: 9 }, poLine({ supplier_id: null }), true)).not.toHaveProperty('partner_id')
  })
})

describe('suggestedFactor', () => {
  it('uses the server suggestion only when a factor is needed and the value is positive', () => {
    const plan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: 24 }
    expect(suggestedFactor(plan)).toBe(24)
    expect(suggestedFactor({ ...plan, suggested_factor: null })).toBe(0)
    expect(suggestedFactor({ ...plan, suggested_factor: -3 })).toBe(0)
    expect(suggestedFactor({ ...plan, needs_factor: false })).toBe(0)
    expect(suggestedFactor(undefined)).toBe(0)
  })
})

describe('payload of a PO-linked document', () => {
  const header = {
    ...emptyHeader(RECEIPT, '2026-12-12'),
    company_id: 2,
    warehouse_id: 32,
    source_type: STOCK_SOURCE_TYPE_CODE.PURCHASE_ORDER,
    source_id: 45,
  }

  it('sends source type and id, the delivery id, and never a price on the linked line', () => {
    const linked = buildPickedLine(poLine(), delivery(), resolvePickUnit('Thùng', 'Cái', UNITS), { qty: 2, factor: 24 })
    //  Giá gõ vào bằng đường nào đó (dán, dữ liệu cũ) cũng không được gửi đi.
    const tampered = { ...linked, unit_cost: 9999, entry_unit_cost: 5000 }
    const payload = buildDocPayload(header, [tampered, emptyLine({ product_id: 5, qty: 1, unit_cost: 1500 })], false)
    expect(payload).toMatchObject({ source_type: 1, source_id: 45 })
    const [sent, free] = payload.lines as Record<string, unknown>[]
    expect(sent).toMatchObject({ source_line_id: 31, unit_cost: null, entry_qty: 2, entry_factor: 24 })
    expect(sent).not.toHaveProperty('entry_unit_cost')
    expect(free).toMatchObject({ unit_cost: 1500 })
  })

  it('does not send source fields for a document without source, so old documents are not overwritten', () => {
    const payload = buildDocPayload({ ...header, source_type: 0, source_id: 0 }, [], false)
    expect(payload).not.toHaveProperty('source_type')
    expect(payload).not.toHaveProperty('source_id')
  })
})
