import { describe, expect, it } from 'vitest'

import { buildCompanyOptions } from './company-options'

describe('buildCompanyOptions', () => {
  //  F5 bấm thử 15/12: hai pháp nhân cùng tên, ô đã chọn không phân biệt được.
  it('tags same-name companies with their short name so the picked one is visible', () => {
    const options = buildCompanyOptions([
      { id: 1, name: 'CÔNG TY TNHH DEGO HOLDING', code: 'DEGO', short_name: 'DEGO' },
      { id: 2, name: 'Công ty TNHH Dego Holding ', code: 'DGH', short_name: 'DEGO HOLDING' },
      { id: 3, name: 'AGRI', code: 'AGRI', short_name: 'AGRI' },
    ])
    expect(options.map((o) => o.label)).toEqual([
      'CÔNG TY TNHH DEGO HOLDING (DEGO)',
      'Công ty TNHH Dego Holding  (DEGO HOLDING)',
      'AGRI',
    ])
    expect(options[0]).toMatchObject({ value: '1', hint: 'DEGO' })
  })

  it('falls back to the code, then the id, when the short name is blank', () => {
    const options = buildCompanyOptions([
      { id: 5, name: 'X', code: 'X1', short_name: ' ' },
      { id: 6, name: 'X' },
    ])
    expect(options.map((o) => o.label)).toEqual(['X (X1)', 'X (id 6)'])
  })

  it('returns nothing for an empty list', () => {
    expect(buildCompanyOptions([])).toEqual([])
  })
})
