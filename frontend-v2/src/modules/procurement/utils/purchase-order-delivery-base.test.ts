import { describe, expect, it } from 'vitest'

import type {
  PurchaseOrderDelivery,
  PurchaseOrderDeliveryStockSync,
  PurchaseOrderItem,
} from '../types/purchase-order-detail'
import {
  applyDeliveriesChange,
  describeDeleteBlocker,
  describeWarehouseMismatch,
  extractReceiptWarning,
  isShipUnitLocked,
  isRequestError,
  snapshotDeliveryBase,
  toDeliveryPayload,
} from './purchase-order-delivery-base'
import { createEmptyPurchaseOrder, toPurchaseOrderPayload } from './purchase-order-draft'

function delivery(overrides: Partial<PurchaseOrderDelivery>): PurchaseOrderDelivery {
  return {
    delivery_no: 1,
    warehouse_code: 'KHO-A',
    carrier_code: '',
    carrier_name: '',
    ship_qty: 10,
    ship_unit: '',
    received_qty: 0,
    promised_date: '',
    expected_date: '',
    received_date: '',
    std_days: 0,
    invoice_no: '',
    invoice_date: '',
    shipping_unit_price: 0,
    shipping_amount: 0,
    qc_result: '',
    extra_request: '',
    progress_note: '',
    ...overrides,
  }
}

function sync(overrides: Partial<PurchaseOrderDeliveryStockSync>): PurchaseOrderDeliveryStockSync {
  return {
    receipt_count: 0,
    receipts: [],
    po_received_qty: 0,
    stock_qty: 0,
    pending_qty: 0,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [],
    is_mismatch: false,
    ...overrides,
  }
}

function receipt(overrides: Partial<PurchaseOrderDeliveryStockSync['receipts'][number]>) {
  return {
    doc_id: 1,
    doc_no: 'PN0001',
    doc_date: '2026-12-01',
    status: 2,
    reason_code: 'NHAP_MUA',
    po_sync_mode: 2,
    qty: 5,
    warehouse_code: 'KHO-A',
    warehouse_name: 'Kho A',
    is_defect: false,
    created_by_name: 'Thủ kho',
    ...overrides,
  }
}

const LOADED = [
  delivery({ id: 11, delivery_no: 1, received_qty: 4, received_date: '2026-12-01', qc_result: 'Đạt' }),
  delivery({ id: 12, delivery_no: 2, received_qty: 0 }),
  delivery({ id: 13, delivery_no: 3, created_source: 2, created_source_label: 'Ngoài kế hoạch' }),
]

describe('applyDeliveriesChange — số gốc lúc tải form (bao-CR-810, tài liệu Kho 03 mục 7.3)', () => {
  it('freezes the load-time receipt numbers on the first edit, not the typed ones', () => {
    const item = { deliveries: LOADED }
    const next = LOADED.map((row) => (row.id === 11 ? { ...row, received_qty: 6 } : row))
    const result = applyDeliveriesChange(item, next)
    expect(result.deliveries[0].base).toEqual({
      received_qty: 4,
      received_date: '2026-12-01',
      qc_result: 'Đạt',
    })
    expect(result.deliveries[0].received_qty).toBe(6)
    //  Lần giao không đụng tới thì không gắn base ở bước này (gắn lúc gửi lên).
    expect(result.deliveries[1].base).toBeUndefined()
    expect(result.delete_delivery_ids).toBeUndefined()
  })

  it('keeps the first base through several edits, so the server still compares with the load-time numbers', () => {
    let item: Pick<PurchaseOrderItem, 'deliveries' | 'delete_delivery_ids'> = { deliveries: LOADED }
    for (const qty of [5, 6, 0]) {
      const next = (item.deliveries ?? []).map((row) =>
        row.id === 11 ? { ...row, received_qty: qty, received_date: '' } : row,
      )
      item = applyDeliveriesChange(item, next)
    }
    expect(item.deliveries[0].base?.received_qty).toBe(4)
    expect(item.deliveries[0].base?.received_date).toBe('2026-12-01')
  })

  it('records a removed saved delivery in delete_delivery_ids, warehouse-added ones included', () => {
    const afterFirst = applyDeliveriesChange({ deliveries: LOADED }, LOADED.filter((row) => row.id !== 13))
    expect(afterFirst.delete_delivery_ids).toEqual([13])
    const afterSecond = applyDeliveriesChange(afterFirst, afterFirst.deliveries.filter((row) => row.id !== 12))
    expect(afterSecond.delete_delivery_ids).toEqual([13, 12])
  })

  it('does not list unsaved rows as deleted and does not repeat an id', () => {
    const withNew = [...LOADED, delivery({ delivery_no: 4 })]
    const removedNew = applyDeliveriesChange({ deliveries: withNew }, LOADED)
    expect(removedNew.delete_delivery_ids).toBeUndefined()
    const once = applyDeliveriesChange({ deliveries: LOADED, delete_delivery_ids: [12] }, LOADED.slice(0, 1))
    expect(once.delete_delivery_ids).toEqual([12, 13])
  })

  it('handles an empty or missing list', () => {
    expect(applyDeliveriesChange({ deliveries: [] }, [])).toEqual({
      deliveries: [],
      delete_delivery_ids: undefined,
    })
    expect(
      applyDeliveriesChange({ deliveries: undefined as unknown as PurchaseOrderDelivery[] }, []).deliveries,
    ).toEqual([])
  })
})

describe('toDeliveryPayload / toPurchaseOrderPayload', () => {
  it('sends base for every saved delivery: an untouched stale row carries its own numbers so the server keeps the stored ones', () => {
    const payload = toDeliveryPayload(LOADED[0])
    expect(payload.base).toEqual(snapshotDeliveryBase(LOADED[0]))
    expect(toDeliveryPayload(delivery({ delivery_no: 9 })).base).toBeUndefined()
  })

  it('keeps blank receipt fields as empty text in the base, never null', () => {
    //  Lỗi lượt rà bao-CR-810: gửi null thì `_merge_with_base` bỏ bảo vệ ô đó, lưu đơn xóa im lặng ngày nhận / kết quả kiểm
    //  mà kho vừa ghi sau lúc tải form.
    const blank = snapshotDeliveryBase(delivery({ id: 1, received_qty: 0, received_date: '', qc_result: '' }))
    expect(blank).toEqual({ received_qty: 0, received_date: '', qc_result: '' })
    const missing = snapshotDeliveryBase({
      ...delivery({ id: 1 }),
      received_date: undefined as unknown as string,
      qc_result: undefined as unknown as string,
    })
    expect(missing.received_date).toBe('')
    expect(missing.qc_result).toBe('')
  })

  it('puts delete_delivery_ids on the line only when something was deleted', () => {
    const order = createEmptyPurchaseOrder()
    const base = {
      product_code: 'VT01',
      product_name: 'Vật tư 01',
      unit: 'Cái',
      qty_order: 10,
      price: 100,
    } as PurchaseOrderItem
    const payload = toPurchaseOrderPayload({
      ...order,
      items: [
        { ...base, id: 1, deliveries: LOADED, delete_delivery_ids: [14] },
        { ...base, id: 2, deliveries: [] },
      ],
    })
    expect(payload.items[0].delete_delivery_ids).toEqual([14])
    expect(payload.items[0].deliveries.every((row) => row.base)).toBe(true)
    expect('delete_delivery_ids' in payload.items[1]).toBe(false)
  })
})

describe('stock sync helpers', () => {
  it('warns about a warehouse change only when goods are already in the ledger elsewhere', () => {
    const posted = sync({ stock_qty: 5, receipts: [receipt({ warehouse_code: 'KHO-A' })] })
    expect(describeWarehouseMismatch('KHO-A', posted)).toBe('')
    expect(describeWarehouseMismatch('KHO-B', posted)).toMatch(/kho lập phiếu chuyển/)
    expect(describeWarehouseMismatch('KHO-B', sync({ stock_qty: 0, receipts: [receipt({})] }))).toBe('')
    expect(describeWarehouseMismatch('KHO-B', undefined)).toBe('')
    //  Phiếu nháp / đã hủy chưa đưa hàng vào sổ: không tính là kho đang giữ hàng.
    const draftOnly = sync({ stock_qty: 5, receipts: [receipt({ status: 1, warehouse_code: 'KHO-C' })] })
    expect(describeWarehouseMismatch('KHO-B', draftOnly)).toBe('')
  })

  it('blocks deleting only for a posted PO-synced receipt (modes 1 and 2), like the server', () => {
    expect(describeDeleteBlocker(sync({ receipts: [receipt({})] }))).toMatch(/PN0001/)
    expect(describeDeleteBlocker(sync({ receipts: [receipt({ po_sync_mode: 1 })] }))).not.toBe('')
    expect(describeDeleteBlocker(sync({ receipts: [receipt({ status: 3 })] }))).toBe('')
    expect(describeDeleteBlocker(sync({ receipts: [receipt({ status: 1 })] }))).toBe('')
    expect(describeDeleteBlocker(sync({ receipts: [receipt({ po_sync_mode: 3 })] }))).toBe('')
    expect(describeDeleteBlocker(undefined)).toBe('')
  })
})

describe('save responses', () => {
  it('reads the receipt warning out of the save sentence', () => {
    expect(extractReceiptWarning('Đã cập nhật')).toBe('')
    expect(extractReceiptWarning('Đã cập nhật. Lần giao 2: kho vừa ghi 3, cộng thêm phần sửa')).toBe(
      'Lần giao 2: kho vừa ghi 3, cộng thêm phần sửa',
    )
    expect(extractReceiptWarning('Đơn đang khóa — chỉ lưu Mã đơn MISA')).toBe('')
    expect(extractReceiptWarning('')).toBe('')
  })

  it('tells a request failure (already toasted by httpClient, network drop included) from a client-side one', () => {
    expect(isRequestError({ isAxiosError: true, response: { status: 409 } })).toBe(true)
    expect(isRequestError({ isAxiosError: true })).toBe(true)
    expect(isRequestError(new TypeError('x is undefined'))).toBe(false)
    expect(isRequestError({ response: { status: 409 } })).toBe(false)
    expect(isRequestError(null)).toBe(false)
  })
})

describe('isShipUnitLocked', () => {
  it('locks the ship unit of a saved delivery that already has goods received, judged by the load-time number', () => {
    expect(isShipUnitLocked(delivery({ id: 1, received_qty: 3 }))).toBe(true)
    expect(isShipUnitLocked(delivery({ id: 1, received_qty: 0 }))).toBe(false)
    //  Người dùng vừa xóa số nhận trong form chưa lưu: máy chủ vẫn còn số cũ nên vẫn khóa.
    expect(
      isShipUnitLocked(delivery({ id: 1, received_qty: 0, base: { received_qty: 3, received_date: null, qc_result: null } })),
    ).toBe(true)
    expect(isShipUnitLocked(delivery({ received_qty: 5 }))).toBe(false)
  })
})
