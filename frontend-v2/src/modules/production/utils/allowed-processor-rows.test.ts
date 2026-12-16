import { describe, expect, it } from 'vitest'

import type { AllowedProcessorRow } from '../types/allowed-processor'
import { markGroupStarts } from './allowed-processor-rows'

const r = (processor_id: number, legal_name_id: number) => ({ processor_id, legal_name_id }) as AllowedProcessorRow

describe('markGroupStarts', () => {
  it('flags only the first row of each consecutive run of the same processor', () => {
    const rows = markGroupStarts([r(1, 1), r(1, 2), r(2, 1), r(1, 3)], 'processor_name')
    expect(rows.map((x) => x.showGroup)).toEqual([true, false, true, true])
  })

  it('groups by legal name in the legal view', () => {
    const rows = markGroupStarts([r(1, 7), r(2, 7), r(2, 8)], 'legal_name')
    expect(rows.map((x) => x.showGroup)).toEqual([true, false, true])
  })

  it('shows every row when sorted by record number (no grouping), and survives an empty list', () => {
    expect(markGroupStarts([r(1, 1), r(1, 1)], 'record_no').map((x) => x.showGroup)).toEqual([true, true])
    expect(markGroupStarts([], 'processor_name')).toEqual([])
  })
})
