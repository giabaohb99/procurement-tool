import { describe, expect, it } from 'vitest'

import { STOCK_DIRECTION_CODE, STOCK_TXN_GROUP_CODE } from '@/shared/constants/statuses'
import type { StockTxnType } from '../types/stock-doc'
import { describeWarehouses } from '../config/stock-doc-crud'
import { isManualTxnType, needsPrice, warehouseNeeds } from './stock-doc-rules'

const base: StockTxnType = {
  id: 1,
  code: 'NHAP_KHAC',
  name: 'Nhập khác',
  direction: STOCK_DIRECTION_CODE.IN,
  bucket: 1,
  txn_group: STOCK_TXN_GROUP_CODE.RECEIPT,
  is_transfer: false,
  is_opening: false,
  is_loss: false,
  item_scope: '',
  description: '',
  source: '',
  sort_order: 1,
  is_active: true,
}

describe('warehouseNeeds', () => {
  it('nhập cần kho nhập, xuất cần kho xuất, chuyển kho cần cả hai, chưa chọn loại thì không cần kho nào', () => {
    expect(warehouseNeeds(base)).toEqual({ from: false, to: true })
    expect(warehouseNeeds({ direction: STOCK_DIRECTION_CODE.OUT, is_transfer: false })).toEqual({ from: true, to: false })
    expect(warehouseNeeds({ direction: STOCK_DIRECTION_CODE.OUT, is_transfer: true })).toEqual({ from: true, to: true })
    expect(warehouseNeeds(undefined)).toEqual({ from: false, to: false })
  })
})

describe('isManualTxnType', () => {
  it('bỏ loại xuất theo đơn, nửa nhập của chuyển kho và loại ngưng dùng', () => {
    expect(isManualTxnType(base)).toBe(true)
    expect(isManualTxnType({ ...base, txn_group: STOCK_TXN_GROUP_CODE.ISSUE_ORDER })).toBe(false)
    expect(isManualTxnType({ ...base, is_transfer: true })).toBe(false)
    expect(isManualTxnType({ ...base, direction: STOCK_DIRECTION_CODE.OUT, is_transfer: true })).toBe(true)
    expect(isManualTxnType({ ...base, is_active: false })).toBe(false)
  })

  it('chuyển công ty: lập bằng loại xuất, nửa nhập do hệ tự sinh', () => {
    const out = { ...base, direction: STOCK_DIRECTION_CODE.OUT, is_company_transfer: true }
    expect(isManualTxnType(out)).toBe(true)
    expect(isManualTxnType({ ...base, is_company_transfer: true })).toBe(false)
  })
})

describe('chuyển công ty', () => {
  it('chỉ cần một kho vì hàng không rời kho, và có đơn giá chuyển', () => {
    const t = { direction: STOCK_DIRECTION_CODE.OUT, is_transfer: false, is_company_transfer: true }
    expect(warehouseNeeds(t)).toEqual({ from: true, to: false })
    expect(needsPrice(t)).toBe(true)
  })

  it('đơn giá chỉ nhập ở phiếu nhập thường, không ở xuất / chuyển kho', () => {
    expect(needsPrice(base)).toBe(true)
    expect(needsPrice({ direction: STOCK_DIRECTION_CODE.OUT, is_transfer: false })).toBe(false)
    expect(needsPrice({ direction: STOCK_DIRECTION_CODE.OUT, is_transfer: true })).toBe(false)
    expect(needsPrice(undefined)).toBe(false)
  })
})

describe('describeWarehouses', () => {
  it('hiện kho đi → kho đến, hoặc một kho, hoặc gạch', () => {
    expect(describeWarehouses({ from_warehouse_code: 'A', to_warehouse_code: 'B' })).toBe('A → B')
    expect(describeWarehouses({ from_warehouse_code: '', to_warehouse_code: 'B' })).toBe('B')
    expect(describeWarehouses({ from_warehouse_code: '', to_warehouse_code: '' })).toBe('—')
  })
})
