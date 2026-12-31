import { describe, expect, it } from 'vitest'

import { checkSpecial, encodeItems, NO_ITEMS, parseSpecial } from './special-items'

const item = { code: 'VT01', name: 'Màng co', qty: 1200.5, unit: 'Cái', note: 'giao trước' }

describe('NVL khách mang qua, Vật tư khác', () => {
  it('reads back exactly what was written', () => {
    expect(parseSpecial(encodeItems([item, { ...item, code: 'VT02', note: '' }]))).toEqual({ kind: 'items', items: [item, { ...item, code: 'VT02', note: '' }] })
  })
  it('keeps the list readable when a name or note holds the separator or a line break', () => {
    expect(parseSpecial(encodeItems([{ ...item, name: 'Hộp | nhỏ', note: 'dòng 1\ndòng 2' }]))).toEqual({ kind: 'items', items: [{ ...item, name: 'Hộp   nhỏ', note: 'dòng 1 dòng 2' }] })
  })
  it('survives the trim done before saving, even with a blank row', () => {
    expect(parseSpecial(encodeItems([{ code: '', name: '', qty: 0, unit: '', note: '' }]).trim())).toMatchObject({ kind: 'items' })
  })
  it('tells unanswered, answered with none, and old free text apart', () => {
    expect(parseSpecial('  ').kind).toBe('empty')
    expect(parseSpecial('không có').kind).toBe('none')
    expect(parseSpecial('Màng co, hộp giấy')).toEqual({ kind: 'text', text: 'Màng co, hộp giấy' })
  })
  it('blocks only the submit, except for a list longer than the server field', () => {
    expect(checkSpecial('', false)).toBe('')
    expect(checkSpecial('', true)).not.toBe('')
    expect(checkSpecial(NO_ITEMS, true)).toBe('')
    expect(checkSpecial('Màng co', true)).not.toBe('')
    expect(checkSpecial(encodeItems([item]), true)).toBe('')
    expect(checkSpecial(encodeItems([{ ...item, qty: 0 }]), true)).not.toBe('')
    expect(checkSpecial(encodeItems(Array.from({ length: 20 }, () => item)), false)).not.toBe('')
  })
})
