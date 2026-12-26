import { describe, expect, it } from 'vitest'

import { buildPrintUrl, DEFAULT_PRINT_OPTIONS, parsePrintOptions, parsePrintQty } from './bom-print-options'

describe('parsePrintQty', () => {
  it('accepts comma and dot decimals and normalizes to a dot string', () => {
    expect(parsePrintQty('1,5').value).toBe('1.5')
    expect(parsePrintQty('1000000000').value).toBe('1000000000')
  })

  it('rejects blank, zero, negative, over 10^9 and more than 6 decimals', () => {
    for (const bad of ['', '  ', '0', '0,000', '-1', '1000000001', '1,1234567', 'abc', '1e3']) {
      expect(parsePrintQty(bad).error, bad).toBeTruthy()
    }
  })
})

describe('parsePrintOptions', () => {
  it('falls back to one level, qty 1 and the default title for an empty or hostile query', () => {
    expect(parsePrintOptions(new URLSearchParams(''))).toEqual(DEFAULT_PRINT_OPTIONS)
    const hostile = parsePrintOptions(new URLSearchParams('levels=ALL&qty=-5&title=%20&loss=x'))
    expect(hostile).toEqual(DEFAULT_PRINT_OPTIONS)
  })

  it('reads levels=all with its qty and the loss switch', () => {
    expect(parsePrintOptions(new URLSearchParams('levels=all&qty=2,5&loss=0'))).toMatchObject({ levels: 'all', qty: '2.5', showLoss: false })
  })

  it('cuts an oversized title to 120 characters', () => {
    expect(parsePrintOptions(new URLSearchParams(`title=${'x'.repeat(500)}`)).title).toHaveLength(120)
  })
})

describe('buildPrintUrl', () => {
  it('writes only what differs from the defaults and round-trips', () => {
    expect(buildPrintUrl(7, DEFAULT_PRINT_OPTIONS)).toBe('/print/production/boms/7')
    const url = buildPrintUrl(7, { levels: 'all', qty: '12.5', title: 'Phiếu A', showLoss: false })
    const back = parsePrintOptions(new URL(url, 'http://x').searchParams)
    expect(back).toEqual({ levels: 'all', qty: '12.5', title: 'Phiếu A', showLoss: false })
  })

  it('keeps a three-decimal qty through the link, and reads a typed 1.000 as one thousand', () => {
    const typed = parsePrintQty('1,234')
    expect(typed.value).toBe('1.234')
    const url = buildPrintUrl(7, { ...DEFAULT_PRINT_OPTIONS, levels: 'all', qty: typed.value ?? '' })
    expect(parsePrintOptions(new URLSearchParams(url.split('?')[1])).qty).toBe('1.234')
    expect(parsePrintQty('1.000').value).toBe('1000')
  })

  it('does not send qty for a one-level sheet', () => {
    expect(buildPrintUrl(7, { ...DEFAULT_PRINT_OPTIONS, qty: '9' })).not.toContain('qty')
  })
})
