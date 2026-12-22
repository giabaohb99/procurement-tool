import { describe, expect, it } from 'vitest'

import { buildConfirmLineNotes } from './confirm-line-note'

const line = (id: number, extra = {}) => ({ id, lot_id: null, lot_no: '', exp_date: null, serial_nos: [] as string[], ...extra })

describe('small line under the item in the confirm dialog (S-XN)', () => {
  it('tells apart the lines the machine split from one item by lot', () => {
    const notes = buildConfirmLineNotes([
      line(1, { lot_id: 5, lot_no: 'L01', exp_date: '2027-06-01', serial_nos: ['A', 'B', 'C'] }),
      line(2, { lot_id: 6, lot_no: 'L02' }),
      line(3),
    ])
    expect([...notes.values()]).toEqual(['Lô L01 · HSD 01/06/2027 · 3 seri', 'Lô L02', 'Không lô'])
  })

  it('stays silent when no line has a lot or a serial, also when the server sends no serials', () => {
    expect(buildConfirmLineNotes([line(1), line(2, { serial_nos: undefined })]).size).toBe(0)
  })

  it('still counts serials on a document without lots', () => {
    expect(buildConfirmLineNotes([line(1, { serial_nos: ['A'] })]).get(1)).toBe('Không lô · 1 seri')
  })
})
