import { describe, expect, it } from 'vitest'

import { STOCK_CONDITION_CODE } from '@/shared/constants/statuses'
import type { StockBalance } from '../types/stock-doc'
import { buildDocForWarehouseUrl, buildTransferPrefillUrl, readDocPrefill } from './stock-doc-prefill'

const balance: StockBalance = {
  id: 1,
  company_id: 3,
  warehouse_id: 31,
  product_id: 77,
  product_code: 'VT&01',
  product_name: 'Nhãn chai 1L / loại A',
  unit_name: 'cái',
  brand_id: 5,
  condition: STOCK_CONDITION_CODE.PENDING_QC,
  lot_id: null,
  qty: '10',
}

function paramsOf(url: string) {
  return new URLSearchParams(url.split('?')[1])
}

describe('transfer prefill from a stock line', () => {
  it('round-trips warehouse, company, product, brand and condition through the URL', () => {
    const url = buildTransferPrefillUrl(balance)
    expect(url.startsWith('/inventory/docs/new?')).toBe(true)
    const params = paramsOf(url)
    expect(params.get('type')).toBe('3')
    const prefill = readDocPrefill(params)
    expect(prefill).toEqual({
      company_id: 3,
      warehouse_id: 31,
      to_warehouse_id: null,
      reason_code: '',
      line: {
        product_id: 77,
        //  Ký tự đặc biệt trong mã / tên không được làm gãy đường dẫn.
        product_code: 'VT&01',
        product_name: 'Nhãn chai 1L / loại A',
        unit_name: 'cái',
        brand_id: 5,
        condition: STOCK_CONDITION_CODE.PENDING_QC,
        lot_id: null,
        lot_no: '',
        owner_type: 1,
        owner_id: 0,
      },
    })
  })

  it('carries lot and owner so the transfer takes from exactly the clicked stock line', () => {
    const prefill = readDocPrefill(
      paramsOf(buildTransferPrefillUrl({ ...balance, lot_id: 12, lot_no: 'L-01', owner_type: 3, owner_id: 40 })),
    )
    expect(prefill.line).toMatchObject({ lot_id: 12, lot_no: 'L-01', owner_type: 3, owner_id: 40 })
  })

  it('leaves the brand empty for shared goods', () => {
    const prefill = readDocPrefill(paramsOf(buildTransferPrefillUrl({ ...balance, brand_id: null })))
    expect(prefill.line?.brand_id).toBeNull()
  })

  it('ignores broken parameters instead of blocking the new doc', () => {
    const prefill = readDocPrefill(new URLSearchParams('warehouse_id=abc&company_id=0&product_id=-4&condition=9'))
    expect(prefill).toEqual({ company_id: null, warehouse_id: null, to_warehouse_id: null, reason_code: '', line: null })
  })

  it('falls back to the usable condition when the condition code is unknown', () => {
    const prefill = readDocPrefill(new URLSearchParams('product_id=5&condition=9&owner_type=7&lot_id=x'))
    expect(prefill.line?.condition).toBe(STOCK_CONDITION_CODE.NORMAL)
    expect(prefill.line).toMatchObject({ owner_type: 1, lot_id: null })
  })
})

describe('prefill of a transfer into Lỗi / Hủy (D15)', () => {
  it('reads the receiving sub and the quantity', () => {
    const prefill = readDocPrefill(new URLSearchParams('type=3&warehouse_id=31&to_warehouse_id=40&product_id=5&qty=12.5'))
    expect(prefill.to_warehouse_id).toBe(40)
    expect(prefill.line?.qty).toBe(12.5)
  })

  it('drops a broken or non-positive quantity', () => {
    for (const qty of ['0', '-3', 'abc', '1.23456']) {
      expect(readDocPrefill(new URLSearchParams(`product_id=5&qty=${qty}`)).line).not.toHaveProperty('qty')
    }
  })
})

describe('prefill of the reason (L6)', () => {
  it('round-trips the reason code on both builders', () => {
    const fromBalance = buildTransferPrefillUrl(balance, { toWarehouseId: 40, reasonCode: 'PHAT_HIEN_LOI' })
    expect(readDocPrefill(paramsOf(fromBalance)).reason_code).toBe('PHAT_HIEN_LOI')
    expect(readDocPrefill(paramsOf(buildDocForWarehouseUrl(3, { id: 31 }, 40, 'XU_LY_XONG'))).reason_code).toBe('XU_LY_XONG')
  })

  it('drops a reason code that is not a plain code, and sends none when absent', () => {
    for (const code of ['', 'phat hien', 'X'.repeat(41), '<b>']) {
      expect(readDocPrefill(new URLSearchParams({ reason_code: code })).reason_code).toBe('')
    }
    expect(paramsOf(buildTransferPrefillUrl(balance)).has('reason_code')).toBe(false)
    expect(paramsOf(buildDocForWarehouseUrl(3, { id: 31 }, 40)).has('reason_code')).toBe(false)
  })
})

describe('building the transfer into Lỗi / Hủy (D15 dialog)', () => {
  it('round-trips the receiving sub and the quantity the dialog chose', () => {
    const prefill = readDocPrefill(paramsOf(buildTransferPrefillUrl(balance, { toWarehouseId: 40, qty: 2.5 })))
    expect(prefill.to_warehouse_id).toBe(40)
    expect(prefill.warehouse_id).toBe(31)
    expect(prefill.line?.qty).toBe(2.5)
  })

  it('sends neither the receiving sub nor a zero or negative quantity when absent', () => {
    for (const qty of [undefined, 0, -1]) {
      const params = paramsOf(buildTransferPrefillUrl(balance, { qty }))
      expect(params.has('qty')).toBe(false)
      expect(params.has('to_warehouse_id')).toBe(false)
    }
  })

  it('opens an empty transfer to the receiving sub when no line was chosen', () => {
    const prefill = readDocPrefill(paramsOf(buildDocForWarehouseUrl(3, { id: 31, company_id: 3 }, 40)))
    expect(prefill).toEqual({ company_id: 3, warehouse_id: 31, to_warehouse_id: 40, reason_code: '', line: null })
  })
})

describe('buildDocForWarehouseUrl', () => {
  it('prefills warehouse and company that readDocPrefill reads back, with no line', () => {
    const url = buildDocForWarehouseUrl(2, { id: 33, company_id: 4 })
    expect(url.startsWith('/inventory/docs/new?')).toBe(true)
    const params = paramsOf(url)
    expect(params.get('type')).toBe('2')
    expect(readDocPrefill(params)).toEqual({ company_id: 4, warehouse_id: 33, to_warehouse_id: null, reason_code: '', line: null })
  })

  it('leaves the company out when the warehouse has none, instead of sending 0 or null', () => {
    for (const company_id of [null, undefined, 0]) {
      const params = paramsOf(buildDocForWarehouseUrl(1, { id: 33, company_id }))
      expect(params.has('company_id')).toBe(false)
      expect(readDocPrefill(params).warehouse_id).toBe(33)
    }
  })
})
