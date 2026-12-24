import { describe, expect, it } from 'vitest'

import { addOptionTags } from './option-tags'

describe('addOptionTags', () => {
  it('takes a pasted column, one option per line, and keeps commas inside a name', () => {
    expect(addOptionTags([], 'PET\r\n\n Carton 5 lớp, không in \nHDPE')).toEqual(['PET', 'Carton 5 lớp, không in', 'HDPE'])
  })

  it('drops duplicates the server would reject', () => {
    expect(addOptionTags(['Đỏ'], 'do\nXanh\nXANH')).toEqual(['Đỏ', 'Xanh'])
  })

  it('ignores blank text', () => {
    expect(addOptionTags(['A'], '   ')).toEqual(['A'])
  })
})
