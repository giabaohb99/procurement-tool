import { describe, expect, it } from 'vitest'

import { PRODUCTION_LINE_STAGE_CODE as LS } from '@/shared/constants/statuses'
import type { ProductionOrderLine } from '../types/production-order'
import {
  diffLineCoordinationForm,
  toLineCoordinationForm,
  validateLineCoordinationForm,
} from './line-coordination-form'

const line: ProductionOrderLine = {
  id: 1,
  line_no: 1,
  sales_order_line_id: 9,
  product_code: 'TP01',
  product_name: 'Thành phẩm',
  unit: 'Chai',
  qty_ordered: 100,
  qty_sample: 2,
  qty_reserved: 0,
  reserve_warehouse_code: '',
  reserve_released: false,
  qty_needed: 102,
  qty_planned: 0,
  qty_produced: 0,
  qty_stocked: 0,
  sample_note: '',
  remaining_to_plan: 102,
  actual_supplier_id: 3,
  stage: LS.PROCESSING,
  materials_ready_date: '2026-12-10T00:00:00',
  qty_materials_ready: 50,
  plan_note: 'Chờ chai',
  lot_no: 'L01',
}

describe('toLineCoordinationForm', () => {
  it('dòng từ máy chủ cũ thiếu hết cột điều phối thì thành bản nháp trống, không undefined', () => {
    const bare = { ...line } as Partial<ProductionOrderLine>
    for (const key of ['actual_supplier_id', 'stage', 'materials_ready_date', 'qty_materials_ready', 'plan_note', 'lot_no'] as const) {
      delete bare[key]
    }
    const form = toLineCoordinationForm(bare as ProductionOrderLine)
    expect(Object.values(form).every((v) => v !== undefined && v !== null)).toBe(true)
    expect(form.stage).toBe(0)
    expect(form.materials_ready_date).toBe('')
  })

  it('ngày kèm giờ chỉ giữ phần ngày', () => {
    expect(toLineCoordinationForm(line).materials_ready_date).toBe('2026-12-10')
  })
})

describe('diffLineCoordinationForm', () => {
  const initial = toLineCoordinationForm(line)

  it('không đổi gì thì không gửi gì', () => {
    expect(diffLineCoordinationForm(initial, { ...initial })).toEqual({})
  })

  it('chỉ gửi đúng cột đã đổi', () => {
    expect(diffLineCoordinationForm(initial, { ...initial, qty_materials_ready: 80, lot_no: 'L02' })).toEqual({
      qty_materials_ready: 80,
      lot_no: 'L02',
    })
  })

  it('xóa trắng ngày thì gửi null để máy chủ xóa', () => {
    expect(diffLineCoordinationForm(initial, { ...initial, materials_ready_date: '' })).toEqual({ materials_ready_date: null })
  })

  it('chỉ thêm khoảng trắng hai đầu thì không tính là đổi; đổi thật thì gửi bản đã cắt', () => {
    expect(diffLineCoordinationForm(initial, { ...initial, plan_note: '  Chờ chai  ' })).toEqual({})
    expect(diffLineCoordinationForm(initial, { ...initial, plan_note: ' Đủ chai ' })).toEqual({ plan_note: 'Đủ chai' })
  })

  it('xóa hết chữ thì gửi chuỗi rỗng (xóa ghi chú)', () => {
    expect(diffLineCoordinationForm(initial, { ...initial, plan_note: '' })).toEqual({ plan_note: '' })
  })

  it('bỏ chọn trạng thái (về 0) thì không gửi mã 0 — máy chủ không nhận', () => {
    expect(diffLineCoordinationForm(initial, { ...initial, stage: 0 })).toEqual({})
  })

  it('bỏ NCC thực tế (về 0) thì gửi 0 — máy chủ nhận 0 là bỏ', () => {
    expect(diffLineCoordinationForm(initial, { ...initial, actual_supplier_id: 0 })).toEqual({ actual_supplier_id: 0 })
  })
})

describe('validateLineCoordinationForm', () => {
  const form = toLineCoordinationForm(line)

  it('bản hợp lệ trả chuỗi rỗng', () => {
    expect(validateLineCoordinationForm(form)).toBe('')
  })

  it('chặn số âm', () => {
    expect(validateLineCoordinationForm({ ...form, qty_sent_to_supplier: -1 })).toMatch(/không được âm/)
  })

  it('chặn chữ vượt trần đúng như schema máy chủ (biên 1000 / 1001)', () => {
    expect(validateLineCoordinationForm({ ...form, coordinator_note: 'a'.repeat(1000) })).toBe('')
    expect(validateLineCoordinationForm({ ...form, coordinator_note: 'a'.repeat(1001) })).toMatch(/1000/)
    expect(validateLineCoordinationForm({ ...form, lot_no: 'a'.repeat(101) })).toMatch(/Số lô/)
  })
})
