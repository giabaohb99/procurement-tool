import { describe, expect, it } from 'vitest'

import { STOCK_DOC_TYPE_CODE, TRANSFER_KIND_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import type { StockDoc, StockDocLine, StockPreviewResult } from '../types/stock-doc'
import { actualQtyAfter, actualQtyError, buildActualQtyRows, changedActualLines, usesActualQty, type ActualQtyRow } from './actual-qty'

const warehouses = [
  { id: 10, warehouse_type: WAREHOUSE_TYPE_CODE.COMPANY },
  { id: 20, warehouse_type: WAREHOUSE_TYPE_CODE.PORT },
  { id: 30, warehouse_type: WAREHOUSE_TYPE_CODE.TRANSIT },
]

function docOf(patch: Partial<StockDoc>): Pick<StockDoc, 'doc_type' | 'transfer_kind' | 'reverses_doc_id' | 'is_auto' | 'warehouse_id'> {
  return { doc_type: STOCK_DOC_TYPE_CODE.TRANSFER, transfer_kind: TRANSFER_KIND_CODE.SEND, reverses_doc_id: null, is_auto: false, warehouse_id: 10, ...patch }
}

function line(patch: Partial<StockDocLine>): StockDocLine {
  return {
    id: 1,
    line_no: 1,
    product_id: 7,
    product_code: 'NHN0210',
    product_name: 'Nhãn chai',
    unit_name: 'Cái',
    brand_id: null,
    condition: 1,
    lot_id: null,
    to_brand_id: null,
    to_condition: null,
    qty: '1050',
    note: '',
    ...patch,
  }
}

const row: ActualQtyRow = {
  lineId: 1,
  lineNo: 1,
  productCode: 'NHN0210',
  productName: 'Nhãn chai',
  unitName: 'Cái',
  requested: 1050,
  factor: 1,
  byEntryUnit: false,
  before: 1000,
}

describe('usesActualQty', () => {
  it('offers the actual-qty column on documents the source keeper confirms', () => {
    expect(usesActualQty(docOf({}), warehouses)).toBe(true)
    expect(usesActualQty(docOf({ transfer_kind: TRANSFER_KIND_CODE.NORMAL }), warehouses)).toBe(true)
    expect(usesActualQty(docOf({ transfer_kind: TRANSFER_KIND_CODE.TO_DEFECT }), warehouses)).toBe(true)
    expect(usesActualQty(docOf({ doc_type: STOCK_DOC_TYPE_CODE.ISSUE, transfer_kind: 0 }), warehouses)).toBe(true)
  })

  it('hides it on receipts, adjustments, internal moves, machine receipts, reversals and auto documents', () => {
    expect(usesActualQty(docOf({ doc_type: STOCK_DOC_TYPE_CODE.RECEIPT, transfer_kind: 0 }), warehouses)).toBe(false)
    expect(usesActualQty(docOf({ doc_type: STOCK_DOC_TYPE_CODE.ADJUSTMENT, transfer_kind: 0 }), warehouses)).toBe(false)
    expect(usesActualQty(docOf({ transfer_kind: TRANSFER_KIND_CODE.INTERNAL }), warehouses)).toBe(false)
    expect(usesActualQty(docOf({ transfer_kind: TRANSFER_KIND_CODE.RECEIVE }), warehouses)).toBe(false)
    expect(usesActualQty(docOf({ reverses_doc_id: 99 }), warehouses)).toBe(false)
    expect(usesActualQty(docOf({ is_auto: true }), warehouses)).toBe(false)
  })

  it('hides it when goods leave the port or the in-transit store (the destination keeper confirms those)', () => {
    expect(usesActualQty(docOf({ transfer_kind: 0, warehouse_id: 20 }), warehouses)).toBe(false)
    expect(usesActualQty(docOf({ warehouse_id: 30 }), warehouses)).toBe(false)
  })

  it('treats a missing transfer kind as a normal transfer', () => {
    expect(usesActualQty(docOf({ transfer_kind: undefined }), warehouses)).toBe(true)
  })
})

describe('buildActualQtyRows', () => {
  const preview: StockPreviewResult = {
    posted: false,
    errors: [],
    warnings: [],
    lines: [
      //  Phiếu chuyển: lần tăng ở kho nhận đứng trước lần giảm ở kho đi — phải lấy đúng lần giảm.
      { line_id: 1, line_no: 1, product_id: 7, warehouse_id: 99, brand_id: null, condition: 1, qty_before: '0', qty_change: '1050', qty_after: '1050' },
      { line_id: 1, line_no: 1, product_id: 7, warehouse_id: 10, brand_id: null, condition: 1, qty_before: '1000', qty_change: '-1050', qty_after: '-50' },
    ],
  }

  it('takes stock-before from the outgoing leg at the source warehouse, not the incoming leg', () => {
    const [built] = buildActualQtyRows({ warehouse_id: 10, lines: [line({})] }, preview)
    expect(built.before).toBe(1000)
    expect(built.requested).toBe(1050)
    expect(built.factor).toBe(1)
  })

  it('works in the entry unit when the line was keyed that way (G20)', () => {
    const [built] = buildActualQtyRows(
      { warehouse_id: 10, lines: [line({ qty: '1200', entry_unit_id: 5, entry_unit_name: 'Thùng', entry_qty: '10', entry_factor: '120' })] },
      null,
    )
    expect(built.requested).toBe(10)
    expect(built.factor).toBe(120)
    expect(built.byEntryUnit).toBe(true)
    expect(built.unitName).toBe('Thùng')
    expect(built.before).toBeNull()
  })

  //  F1: không có lần đổi tồn (xác nhận bị 400 không kèm tồn) là *chưa tính*; có lần đổi mà tồn null mới là bị che.
  it('marks stock hidden only when the server sent the leg with a null stock', () => {
    const [notComputed] = buildActualQtyRows({ warehouse_id: 10, lines: [line({})] }, { ...preview, lines: [] })
    expect(notComputed.before).toBeNull()
    expect(notComputed.beforeHidden).toBe(false)
    const hidden: StockPreviewResult = {
      ...preview,
      lines: [{ ...preview.lines[1], qty_before: null, qty_after: null }],
    }
    const [masked] = buildActualQtyRows({ warehouse_id: 10, lines: [line({})] }, hidden)
    expect(masked.before).toBeNull()
    expect(masked.beforeHidden).toBe(true)
  })

  //  N6 (quy đổi đợt 2): 10 Thùng × 24 sửa tay còn 238 Chai, hay 3 Kiện không quy cách: số kiện không suy ra số tồn.
  it('asks a hand-fixed or no-pack-size line in the stock unit and sends qty, never entry_qty', () => {
    const rows = buildActualQtyRows(
      {
        warehouse_id: 10,
        lines: [
          line({ id: 1, qty: '238', unit_name: 'Chai', entry_unit_id: 5, entry_unit_name: 'Thùng', entry_qty: '10', entry_factor: '24', qty_overridden: true }),
          line({ id: 2, qty: '2150', unit_name: 'Cái', entry_unit_id: 6, entry_unit_name: 'Kiện', entry_qty: '3', entry_factor: null, qty_overridden: true }),
        ],
      },
      null,
    )
    expect(rows.map((r) => [r.requested, r.factor, r.byEntryUnit, r.unitName])).toEqual([
      [238, 1, false, 'Chai'],
      [2150, 1, false, 'Cái'],
    ])
    expect(changedActualLines(rows, new Map([[1, 200]]))).toEqual([{ line_id: 1, qty: 200 }])
  })

  it('never divides by a zero factor coming from bad data', () => {
    const [built] = buildActualQtyRows({ warehouse_id: 10, lines: [line({ entry_unit_id: 5, entry_qty: '3', entry_factor: '0' })] }, null)
    expect(built.factor).toBe(1)
  })

  it('returns no rows for a document without lines', () => {
    expect(buildActualQtyRows({ warehouse_id: 10, lines: undefined }, null)).toEqual([])
  })
})

describe('actualQtyError', () => {
  it('blocks zero, negative, empty and non-numbers', () => {
    expect(actualQtyError(row, 0)).toMatch(/lớn hơn 0/)
    expect(actualQtyError(row, -5)).toMatch(/lớn hơn 0/)
    expect(actualQtyError(row, null)).toMatch(/lớn hơn 0/)
    expect(actualQtyError(row, Number.NaN)).toMatch(/lớn hơn 0/)
  })

  it('blocks more than the quantity on the document', () => {
    expect(actualQtyError({ ...row, before: null }, 1051)).toMatch(/Không lớn hơn số trên phiếu/)
  })

  it('blocks more than the source stock, comparing in stock units', () => {
    expect(actualQtyError(row, 1001)).toMatch(/Vượt tồn/)
    expect(actualQtyError({ ...row, requested: 10, factor: 120, before: 1000 }, 9)).toMatch(/Vượt tồn/)
    expect(actualQtyError({ ...row, requested: 10, factor: 120, before: 1000 }, 8)).toBeNull()
  })

  it('accepts a short pick within stock and skips the stock check when stock is hidden', () => {
    expect(actualQtyError(row, 1000)).toBeNull()
    expect(actualQtyError({ ...row, before: null }, 1050)).toBeNull()
  })
})

describe('actualQtyAfter', () => {
  it('subtracts the actual quantity in stock units', () => {
    expect(actualQtyAfter(row, 1000)).toBe(0)
    expect(actualQtyAfter({ ...row, factor: 120, before: 1200 }, 2)).toBe(960)
  })

  it('is unknown when stock is hidden or the cell is empty', () => {
    expect(actualQtyAfter({ ...row, before: null }, 10)).toBeNull()
    expect(actualQtyAfter(row, null)).toBeNull()
  })
})

describe('changedActualLines', () => {
  it('sends only lines whose actual quantity differs from the document', () => {
    const rows = [row, { ...row, lineId: 2, requested: 1000 }]
    const values = new Map<number, number | null>([
      [1, 1000],
      [2, 1000],
    ])
    expect(changedActualLines(rows, values)).toEqual([{ line_id: 1, qty: 1000 }])
  })

  it('sends nothing when the keeper changed nothing, so the old confirm call is unchanged', () => {
    expect(changedActualLines([row], new Map([[1, 1050]]))).toEqual([])
    expect(changedActualLines([row], new Map())).toEqual([])
  })

  it('never sends an empty cell', () => {
    expect(changedActualLines([row], new Map([[1, null]]))).toEqual([])
  })

  it('sends only entry_qty for a line typed in its entry unit, never both fields (N3)', () => {
    //  Rà hợp đồng N3: gửi số thùng vào `qty` thì máy hiểu là số cái, 9 thùng thành 9 cái; gửi cả hai ô thì máy trả 422.
    const boxes = { ...row, requested: 10, factor: 120, byEntryUnit: true, before: 1200 }
    expect(changedActualLines([boxes], new Map([[1, 9]]))).toEqual([{ line_id: 1, entry_qty: 9 }])
    expect(changedActualLines([boxes], new Map([[1, 10]]))).toEqual([])
  })
})
