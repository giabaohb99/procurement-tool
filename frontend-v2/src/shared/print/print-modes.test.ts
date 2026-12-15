import { describe, expect, it } from 'vitest'

import { PRINT_TEMPLATES, readCommonPrintTemplate, resolveCommonPrintMode } from './print-modes'

describe('print-modes (ba chế độ dùng chung)', () => {
  it('keeps the three common modes in order', () => {
    expect(PRINT_TEMPLATES.map((template) => template.value)).toEqual(['normal-signed', 'normal-unsigned', 'tax'])
  })

  it('maps each mode to its two flags; tax never shows signatures', () => {
    expect(resolveCommonPrintMode('normal-signed')).toEqual({ taxMode: false, showSignature: true })
    expect(resolveCommonPrintMode('normal-unsigned')).toEqual({ taxMode: false, showSignature: false })
    expect(resolveCommonPrintMode('tax')).toEqual({ taxMode: true, showSignature: false })
  })

  it('falls back to the signed mode for missing, unknown or purchasing-only values', () => {
    expect(readCommonPrintTemplate(null)).toBe('normal-signed')
    expect(readCommonPrintTemplate('bogus')).toBe('normal-signed')
    expect(readCommonPrintTemplate('purchasing-signed')).toBe('normal-signed')
  })
})
