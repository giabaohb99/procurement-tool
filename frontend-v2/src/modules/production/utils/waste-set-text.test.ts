import { describe, expect, it } from 'vitest'

import { summarizeItemNames } from './waste-set-text'
import { pickCopyName } from './pick-copy-name'

describe('summarizeItemNames', () => {
  it('shows the first names and counts the rest', () => {
    expect(summarizeItemNames([])).toBe('Chưa có khoản nào')
    expect(summarizeItemNames(['A', 'B', 'C'])).toBe('A, B, C')
    expect(summarizeItemNames(['A', 'B', 'C', 'D', 'E'])).toBe('A, B, C +2')
  })
})

describe('pickCopyName', () => {
  it('skips names already used, ignoring case and extra spaces', () => {
    expect(pickCopyName('Điện', ['Điện'])).toBe('Điện (bản sao)')
    expect(pickCopyName('Điện', ['Điện', 'ĐIỆN  (bản sao)'])).toBe('Điện (bản sao 2)')
  })

  it('never exceeds the 60 characters the server accepts', () => {
    const name = 'x'.repeat(60)
    expect(pickCopyName(name, [name])).toHaveLength(60)
  })
})
