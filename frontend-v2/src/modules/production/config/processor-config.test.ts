import { describe, expect, it } from 'vitest'

import { CONTRACT_EXPIRY } from '@/shared/constants/statuses'
import type { CrudRecord } from '@/shared/crud/types'
import { CONTRACT_CRUD_CONFIG, EXPIRY_FILTER_OPTIONS } from './contract-crud'
import { SUPPLIER_CRUD_CONFIG } from './supplier-crud'

/**
 * bao-CR-818 (rà cụm 2, C2 + N8; rà cụm 1 vòng 2, M4): cấu hình màn Hợp đồng và Nhà cung cấp gửi đúng trường, đúng tham số
 * mà máy chủ nhận. Khung `CrudListPage` đưa `key` của ô lọc nhanh thẳng thành tham số URL / API, nên `key` ở đây phải trùng tên
 * tham số máy chủ đọc (`contract/controller.py` hàm `list_`, `supplier/controller.py`).
 */
const field = (config: { formFields: unknown }, name: string) => {
  if (!Array.isArray(config.formFields)) throw new Error('formFields phải là mảng')
  const found = (config.formFields as { name: string }[]).find((f) => f.name === name)
  if (!found) throw new Error(`thiếu ô ${name}`)
  return found as { name: string; type?: string; defaultValue?: unknown; showWhen?: (v: CrudRecord) => boolean }
}

describe('màn Hợp đồng', () => {
  it('ô lọc nhanh dùng đúng tên tham số máy chủ', () => {
    const keys = (CONTRACT_CRUD_CONFIG.quickFilters ?? []).map((q) => q.key)
    expect(keys).toEqual(expect.arrayContaining(['expiry', 'company_id', 'is_processing']))
    const proc = CONTRACT_CRUD_CONFIG.quickFilters?.find((q) => q.key === 'is_processing')
    expect(proc?.options?.map((o) => o.value)).toEqual(['true', 'false'])
  })

  it('ô Công ty ký chỉ hiện khi đọc được danh mục công ty (N4)', () => {
    const company = CONTRACT_CRUD_CONFIG.quickFilters?.find((q) => q.key === 'company_id')
    expect(company?.permission).toEqual({ entity: 'company', action: 'read' })
  })

  it('ô Tình trạng hạn: ba mã của bộ CONTRACT_EXPIRY cộng renewing, no_end (N3)', () => {
    expect(EXPIRY_FILTER_OPTIONS.map((o) => o.value)).toEqual([
      ...CONTRACT_EXPIRY.map((c) => c.value),
      'renewing',
      'no_end',
    ])
  })

  it('Đang gia hạn chỉ hiện ở hợp đồng gia công có ngày hết hạn (C2)', () => {
    const renewing = field(CONTRACT_CRUD_CONFIG, 'is_renewing').showWhen!
    expect(renewing({ end_date: '2026-01-01', is_processing: false })).toBe(false)
    expect(renewing({ end_date: '2026-01-01', is_processing: null })).toBe(false)
    expect(renewing({ end_date: '', is_processing: true })).toBe(false)
    expect(renewing({ end_date: '2026-01-01', is_processing: true })).toBe(true)
  })

  it('Ghi chú gia hạn chỉ hiện khi đang gia hạn (C2)', () => {
    const note = field(CONTRACT_CRUD_CONFIG, 'renewal_note').showWhen!
    expect(note({ end_date: '2026-01-01', is_processing: true, is_renewing: false })).toBe(false)
    expect(note({ end_date: '2026-01-01', is_processing: false, is_renewing: true })).toBe(false)
    expect(note({ end_date: '2026-01-01', is_processing: true, is_renewing: true })).toBe(true)
  })

  it('buildPayload: bỏ cờ gia công thì xóa luôn đang gia hạn và ghi chú (G10, M4)', () => {
    const build = CONTRACT_CRUD_CONFIG.buildPayload!
    expect(build({ is_processing: false, is_renewing: true, renewal_note: 'đang ký lại', title: 'A' })).toEqual({
      is_processing: false,
      is_renewing: false,
      renewal_note: '',
      title: 'A',
    })
    const kept = { is_processing: true, is_renewing: true, renewal_note: 'đang ký lại' }
    expect(build(kept)).toEqual(kept)
    //  `null` = để máy chủ tự đặt theo cờ nơi gia công: không đụng hai ô kia.
    expect(build({ is_processing: null, is_renewing: true })).toEqual({ is_processing: null, is_renewing: true })
  })
})

describe('màn Nhà cung cấp', () => {
  it('biểu mẫu có ô Nơi gia công gửi trường is_processor, mặc định tắt', () => {
    const f = field(SUPPLIER_CRUD_CONFIG, 'is_processor')
    expect(f.type).toBe('switch')
    expect(f.defaultValue).toBe(false)
  })

  it('has an internal factory switch right after the processor one, off by default', () => {
    expect(field(SUPPLIER_CRUD_CONFIG, 'is_internal')).toMatchObject({ type: 'switch', label: 'Nhà máy nội bộ', defaultValue: false })
    const names = (SUPPLIER_CRUD_CONFIG.formFields as { name: string }[]).map((f) => f.name)
    expect(names.indexOf('is_internal')).toBe(names.indexOf('is_processor') + 1)
  })

  it('ô lọc nhanh Nơi gia công gửi is_processor=true|false', () => {
    const q = SUPPLIER_CRUD_CONFIG.quickFilters?.find((x) => x.key === 'is_processor')
    expect(q?.options?.map((o) => o.value)).toEqual(['true', 'false'])
  })
})
