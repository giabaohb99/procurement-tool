import { describe, expect, it } from 'vitest'

import type { MaterialNeedLine } from '../types/bom-waste'
import { groupMaterialLines } from './material-groups'

const line = (code: string, roles: number[], level = 1, parent = 'HH') => ({ component_code: code, line_roles: roles, level, parent_product_code: parent }) as MaterialNeedLine
const lines = [line('CHAI', [1]), line('PHI', [11]), line('NL1', [9]), line('NAP', [2]), line('NL2', [9]), line('SAU', [9], 2, 'RUOT'), line('KHAC', [13])]

describe('groupMaterialLines', () => {
  it('groups by kind in order of appearance and drops fee lines', () => {
    const groups = groupMaterialLines(lines, false)
    expect(groups.map((g) => [g.label, g.lines.map((l) => l.component_code).join(',')])).toEqual([
      ['Bao bì chứa', 'CHAI'], ['Nguyên liệu', 'NL1,NL2'], ['Nắp', 'NAP'],
    ])
  })

  it('adds one group per inner product when inner materials are opened', () => {
    expect(groupMaterialLines(lines, true).at(-1)).toMatchObject({ label: 'Trong RUOT', lines: [{ component_code: 'SAU' }] })
  })

  it('keeps a merged line whose first role is a fee, under its material role', () => {
    expect(groupMaterialLines([line('CHUNG', [11, 7])], false)).toMatchObject([{ label: 'Vật tư khác' }])
  })
})
