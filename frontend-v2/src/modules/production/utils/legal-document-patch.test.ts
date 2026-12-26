import { describe, expect, it } from 'vitest'

import type { LegalDocument } from '../types/legal'
import { DOC_LIMITS, emptyDocumentForm, formFromDocument, renewalForm, toCreateBody, validateDocumentForm } from './legal-document-form'
import { buildDocumentPatch } from './legal-document-patch'

const doc: LegalDocument = {
  id: 1, legal_record_id: 2, doc_type: 1, doc_type_label: 'Ủy quyền', doc_no: '12/UQ', issued_date: '2026-01-01', valid_from: '2026-01-01',
  valid_to: '2027-03-01', is_perpetual: false, is_renewing: false, renewal_note: '', supplier_id: null, note: '', is_active: true,
}

describe('buildDocumentPatch', () => {
  it('sends nothing when nothing changed', () => {
    expect(buildDocumentPatch(doc, formFromDocument(doc))).toEqual({})
  })

  it('turning on Vô hạn on a dated paper sends valid_to: null EXPLICITLY (omitting it would keep the old date)', () => {
    const patch = buildDocumentPatch(doc, { ...formFromDocument(doc), is_perpetual: true })
    expect(patch).toEqual({ is_perpetual: true, valid_to: null })
  })

  it('clearing a date sends null, not an empty string and not an omitted key', () => {
    const patch = buildDocumentPatch(doc, { ...formFromDocument(doc), valid_from: '', issued_date: '' })
    expect(patch).toEqual({ valid_from: null, issued_date: null })
    expect('valid_to' in patch).toBe(false)
  })

  it('already-perpetual paper with a stale date still wipes the date once, then stays quiet', () => {
    const stale = { ...doc, is_perpetual: true }
    expect(buildDocumentPatch(stale, formFromDocument(stale))).toEqual({ valid_to: null })
    expect(buildDocumentPatch({ ...stale, valid_to: null }, formFromDocument({ ...stale, valid_to: null }))).toEqual({})
  })

  it('only sends the cells that changed, trimming text like the server does', () => {
    const patch = buildDocumentPatch(doc, { ...formFromDocument(doc), doc_no: '  13/UQ ', supplier_id: 5 })
    expect(patch).toEqual({ doc_no: '13/UQ', supplier_id: 5 })
  })

  it('clearing the processor sends supplier_id: null', () => {
    expect(buildDocumentPatch({ ...doc, supplier_id: 4 }, { ...formFromDocument(doc), supplier_id: null })).toEqual({ supplier_id: null })
  })
})

describe('validateDocumentForm / toCreateBody', () => {
  it('rejects an expiry date before the start date with the server sentence', () => {
    expect(validateDocumentForm({ ...emptyDocumentForm(), valid_from: '2026-05-01', valid_to: '2026-04-30' })).toBe(
      'Ngày hết hạn không được trước ngày bắt đầu hiệu lực',
    )
  })

  it('same day is fine; Vô hạn ignores a leftover expiry date in the box', () => {
    expect(validateDocumentForm({ ...emptyDocumentForm(), valid_from: '2026-05-01', valid_to: '2026-05-01' })).toBeNull()
    //  duoc-CR-914 (L8): giấy hết hạn trước ngày cấp từng lưu được; giấy cũ đang sai mà không đổi ngày thì vẫn sửa ô khác.
    const beforeIssued = { ...emptyDocumentForm(), issued_date: '2026-05-01', valid_to: '2026-04-30' }
    expect(validateDocumentForm(beforeIssued)).toBe('Ngày hết hạn không được trước ngày cấp')
    expect(validateDocumentForm(beforeIssued, { checkDates: false })).toBeNull()
    expect(validateDocumentForm({ ...beforeIssued, valid_to: '2026-05-01' })).toBeNull()
    expect(validateDocumentForm({ ...emptyDocumentForm(), valid_from: '2026-05-01', valid_to: '2020-01-01', is_perpetual: true })).toBeNull()
  })

  it('rejects dates outside 1950 to 2100 and over-long text (document number of 101 chars)', () => {
    expect(validateDocumentForm({ ...emptyDocumentForm(), valid_to: '2101-01-01' })).toMatch(/1950 đến 2100/)
    expect(validateDocumentForm({ ...emptyDocumentForm(), issued_date: '1949-12-31' })).toMatch(/1950 đến 2100/)
    expect(validateDocumentForm({ ...emptyDocumentForm(), doc_no: 'x'.repeat(DOC_LIMITS.docNo + 1) })).toMatch(/Số giấy tối đa 100/)
    expect(validateDocumentForm({ ...emptyDocumentForm(), doc_no: 'x'.repeat(DOC_LIMITS.docNo) })).toBeNull()
  })

  it('renewal mode needs an expiry date or Vô hạn; plain add does not', () => {
    const noDate = { ...emptyDocumentForm(), doc_no: 'X' }
    expect(validateDocumentForm(noDate, { renewing: true })).toMatch(/Gia hạn phải có ngày hết hạn/)
    expect(validateDocumentForm(noDate)).toBeNull()
    expect(validateDocumentForm({ ...noDate, valid_to: '2030-01-01' }, { renewing: true })).toBeNull()
    expect(validateDocumentForm({ ...noDate, is_perpetual: true }, { renewing: true })).toBeNull()
    expect(validateDocumentForm({ ...noDate, is_perpetual: true, valid_to: '2020-01-01' }, { renewing: true })).toBeNull()
  })

  it('renew body carries replaces_id once and keeps type and processor of the old paper', () => {
    const form = { ...renewalForm({ ...doc, supplier_id: 8 }), doc_no: '99', valid_to: '2029-01-01' }
    const body = toCreateBody(form, doc.id)
    expect(body).toMatchObject({ doc_type: 1, supplier_id: 8, doc_no: '99', valid_to: '2029-01-01', replaces_id: 1 })
    expect('replaces_id' in toCreateBody(form)).toBe(false)
  })

  it('perpetual create sends valid_to null even if a date was typed before ticking', () => {
    expect(toCreateBody({ ...emptyDocumentForm(), valid_to: '2030-01-01', is_perpetual: true }).valid_to).toBeNull()
  })
})
