import { describe, expect, it } from 'vitest'

import { BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import { type BomDraft, type BomDraftLine, MAX_BOM_LINES, emptyLine } from './bom-draft'
import { locateServerErrorLine, validateBomDraft } from './bom-draft-validation'

const header: BomDraft['header'] = { processor_id: null, purpose: 1, company_id: null, carton_qty: 0, box_qty: 0, base_qty: '1', base_unit_id: 1, density: null, valid_from: null, valid_to: null, note: '' }
const good = (patch: Partial<BomDraftLine> = {}): BomDraftLine => ({ ...emptyLine(), component_id: 5, component_code: 'A', qty: '1', ...patch })
const draft = (lines: BomDraftLine[], h: Partial<typeof header> = {}): BomDraft => ({ header: { ...header, ...h }, lines })

describe('validateBomDraft', () => {
  it('accepts a valid draft and ignores blank lines', () => {
    expect(validateBomDraft(draft([good(), emptyLine(), emptyLine()]))).toEqual([])
  })
  it('flags zero, missing and absurd quantities', () => {
    expect(validateBomDraft(draft([good({ qty: '0' })]))[0].message).toContain('lớn hơn 0')
    expect(validateBomDraft(draft([good({ qty: null })]))[0].message).toContain('thiếu lượng')
    expect(validateBomDraft(draft([good({ qty: '1000000000000' })]))[0].message).toContain('quá lớn')
  })
  it('allows an empty quantity only for a code-less line the processor supplies', () => {
    const ok = { ...emptyLine(), component_text: 'Nhãn do nơi gia công in', supplied_by: BOM_SUPPLIER_CODE.PROCESSOR }
    expect(validateBomDraft(draft([ok]))).toEqual([])
    expect(validateBomDraft(draft([{ ...ok, component_id: 3 }]))).toHaveLength(1)
  })
  it('flags a line with a quantity but neither a code nor a description (not silently dropped)', () => {
    const issues = validateBomDraft(draft([{ ...emptyLine(), qty: '1' }]))
    expect(issues.some((i) => i.message.includes('mã thành phần hoặc mô tả'))).toBe(true)
  })
  it('flags over-long text, huge loss and density', () => {
    expect(validateBomDraft(draft([good({ note: 'x'.repeat(256) })]))).toHaveLength(1)
    expect(validateBomDraft(draft([good({ loss_pct: '101' })]))[0].message).toContain('100')
    expect(validateBomDraft(draft([good({ density: '0' })]))[0].message).toContain('tỷ trọng')
  })
  it('rejects more than 200 kept lines', () => {
    const lines = Array.from({ length: MAX_BOM_LINES + 1 }, () => good())
    expect(validateBomDraft(draft(lines))[0].message).toContain('200')
  })
  it('checks the header: base qty, tax company, date order, note length', () => {
    expect(validateBomDraft(draft([good()], { base_qty: null }))[0].message).toContain('Lượng gốc')
    expect(validateBomDraft(draft([good()], { base_qty: '0' }))).toHaveLength(1)
    expect(validateBomDraft(draft([good()], { purpose: 2 }))[0].message).toContain('công ty')
    expect(validateBomDraft(draft([good()], { valid_from: '2026-02-01', valid_to: '2026-01-01' }))).toHaveLength(1)
    expect(validateBomDraft(draft([good()], { note: 'x'.repeat(501) }))).toHaveLength(1)
  })
})

describe('locateServerErrorLine', () => {
  const lines = [emptyLine(), good(), good()]
  const err = (data: unknown) => ({ response: { data } })
  it('maps a 400 "Dòng N:" message to the Nth KEPT line (blank lines do not count)', () => {
    expect(locateServerErrorLine(err({ message: 'Dòng 2: mã thành phần không có' }), lines)).toBe(lines[2].uid)
  })
  it('maps a 422 loc [body, items, n] to the nth kept line', () => {
    const e = err({ error: { message: 'x', details: [{ loc: ['body', 'items', 0, 'qty'] }] } })
    expect(locateServerErrorLine(e, lines)).toBe(lines[1].uid)
  })
  it('returns null for general errors, out-of-range lines and garbage', () => {
    expect(locateServerErrorLine(err({ message: 'Định mức bị vòng lặp' }), lines)).toBeNull()
    expect(locateServerErrorLine(err({ message: 'Dòng 9: x' }), lines)).toBeNull()
    expect(locateServerErrorLine(null, lines)).toBeNull()
    expect(locateServerErrorLine(new Error('mất mạng'), lines)).toBeNull()
  })
})
