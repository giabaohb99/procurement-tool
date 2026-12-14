import { describe, expect, it } from 'vitest'

import { QC_CONCLUSION_CODE, QC_KIND_CODE } from '@/shared/constants/statuses'
import { DEFAULT_LAB_CRITERIA, MAX_CRITERIA, initialInspectionInput, previewConclusion, validateInspection } from './qc-inspection'

const kcs = () => initialInspectionInput(QC_KIND_CODE.KCS, 1000)
const lab = () => initialInspectionInput(QC_KIND_CODE.LAB, 2)

describe('initialInspectionInput', () => {
  it('KCS mới: kiểm cả số yêu cầu, mặc định đạt hết', () => {
    expect(kcs()).toMatchObject({ qty_received: 1000, qty_passed: 1000, qty_failed: 0, criteria: [] })
  })
  it('Lab mới: số mẫu = số yêu cầu, 5 tiêu chí điền sẵn đều đạt', () => {
    expect(lab().sample_qty).toBe(2)
    expect(lab().criteria.map((c) => c.name)).toEqual([...DEFAULT_LAB_CRITERIA])
  })
  it('luôn là bản nháp (complete = false) — chốt là thao tác riêng', () => {
    expect(kcs().complete).toBe(false)
    expect(lab().complete).toBe(false)
  })
})

describe('validateInspection', () => {
  it('KCS: đạt + lỗi vượt thực nhận thì chặn, bằng đúng thì cho', () => {
    expect(validateInspection(QC_KIND_CODE.KCS, { ...kcs(), qty_received: 10, qty_passed: 8, qty_failed: 3 })).toMatch(/vượt/)
    expect(validateInspection(QC_KIND_CODE.KCS, { ...kcs(), qty_received: 10, qty_passed: 7, qty_failed: 3 })).toBe('')
  })
  it('Lab: mẫu lỗi vượt số mẫu kiểm thì chặn', () => {
    expect(validateInspection(QC_KIND_CODE.LAB, { ...lab(), sample_qty: 2, sample_failed: 3 })).toMatch(/mẫu lỗi/)
  })
  it('Lab: tiêu chí tên trống / chỉ khoảng trắng thì chặn', () => {
    expect(validateInspection(QC_KIND_CODE.LAB, { ...lab(), criteria: [{ name: '  ', passed: true, note: '' }] })).not.toBe('')
  })
  it('Lab: quá 50 tiêu chí thì chặn (máy chủ trần 50)', () => {
    const many = Array.from({ length: MAX_CRITERIA + 1 }, (_, i) => ({ name: `T${i}`, passed: true, note: '' }))
    expect(validateInspection(QC_KIND_CODE.LAB, { ...lab(), criteria: many })).not.toBe('')
  })
  it('thiếu ngày kiểm thì chặn', () => {
    expect(validateInspection(QC_KIND_CODE.KCS, { ...kcs(), inspected_at: '' })).not.toBe('')
  })
})

describe('previewConclusion — khớp _conclude của máy chủ', () => {
  it('KCS đạt chỉ khi ba mục đạt và không có SL lỗi', () => {
    expect(previewConclusion(QC_KIND_CODE.KCS, kcs())).toBe(QC_CONCLUSION_CODE.PASS)
    expect(previewConclusion(QC_KIND_CODE.KCS, { ...kcs(), qty_failed: 1 })).toBe(QC_CONCLUSION_CODE.FAIL)
    expect(previewConclusion(QC_KIND_CODE.KCS, { ...kcs(), documents_match: false })).toBe(QC_CONCLUSION_CODE.FAIL)
  })
  it('Lab: một tiêu chí không đạt là Không đạt, dù không có mẫu lỗi', () => {
    const input = lab()
    input.criteria[2] = { ...input.criteria[2], passed: false }
    expect(previewConclusion(QC_KIND_CODE.LAB, input)).toBe(QC_CONCLUSION_CODE.FAIL)
  })
  it('Lab không có tiêu chí nào và không mẫu lỗi thì Đạt (như máy chủ: all([]) = True)', () => {
    expect(previewConclusion(QC_KIND_CODE.LAB, { ...lab(), criteria: [] })).toBe(QC_CONCLUSION_CODE.PASS)
  })
})
