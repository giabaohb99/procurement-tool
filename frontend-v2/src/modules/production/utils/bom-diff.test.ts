import { describe, expect, it } from 'vitest'

import type { BomLine, BomSummary } from '../types/bom'
import { diffBomHeader, diffBomLines, diffBoms, lineMatchKey } from './bom-diff'

let seq = 0
function line(over: Partial<BomLine> = {}): BomLine {
  seq += 1
  return {
    id: seq, bom_id: 1, line_no: over.line_no ?? seq, line_role: 1, line_role_label: 'Nguyên liệu', component_id: 10, component_code: 'VT-01',
    component_name: 'Vật tư', component_text: '', component_bom_id: null, qty: 1, qty_basis: 1, qty_basis_label: 'Theo đơn vị', unit_id: 5,
    unit_name: 'cái', density: null, loss_pct: null, supplied_by: 1, supplied_by_label: 'Bên mình', same_as_product_id: null, note: '', ...over,
  }
}

function head(over: Partial<BomSummary> = {}): BomSummary {
  return {
    id: 1, code: 'B1', product_id: 1, product_code: 'SP', product_name: 'SP', version_no: 1, replaces_bom_id: null, status: 3, status_label: 'Hiệu lực',
    is_default: false, processor_id: null, processor_name: '', carton_qty: 24, box_qty: null, base_qty: 1, base_unit_id: 1, base_unit_name: 'Chai', density: null,
    purpose: 1, purpose_label: 'Nội bộ', company_id: null, company_name: '', valid_from: null, valid_to: null, note: '', line_count: 0, unnamed_line_count: 0,
    created_at: '', updated_at: '', ...over,
  }
}

describe('diffBomLines', () => {
  it('two identical versions have only same rows and zero counts', () => {
    const rows = [line({ line_no: 1 }), line({ line_no: 2, component_id: 11 })]
    const { summary } = diffBomLines(rows, rows.map((r) => ({ ...r })))
    expect(summary).toMatchObject({ added: 0, removed: 0, changed: 0, same: 2 })
  })

  it('classifies added, removed and changed lines', () => {
    const before = [line({ line_no: 1, component_id: 1 }), line({ line_no: 2, component_id: 2 })]
    const after = [line({ line_no: 1, component_id: 1, qty: 2 }), line({ line_no: 3, component_id: 3 })]
    const { rows, summary } = diffBomLines(before, after)
    expect(summary).toMatchObject({ added: 1, removed: 1, changed: 1, same: 0 })
    expect(rows.find((r) => r.kind === 'changed')?.changed).toEqual(['qty'])
  })

  it('treats 1 and 1.000000 (and 1,02 vs 1.02 as numbers) as the same quantity but 1 vs 1.02 as changed', () => {
    const same = diffBomLines([line({ qty: 1 })], [line({ qty: '1.000000' as unknown as number })])
    expect(same.summary.same).toBe(1)
    const diff = diffBomLines([line({ qty: 1 })], [line({ qty: 1.02 })])
    expect(diff.rows[0].changed).toEqual(['qty'])
  })

  it('does not lose a tiny difference (0.000001) to float rounding', () => {
    const { summary } = diffBomLines([line({ qty: '0.000001' as unknown as number })], [line({ qty: '0.000002' as unknown as number })])
    expect(summary.changed).toBe(1)
  })

  it('reports loss, basis and supplier changes on separate fields', () => {
    const { rows, summary } = diffBomLines(
      [line({ loss_pct: 2 })],
      [line({ loss_pct: 0, qty_basis: 2, supplied_by: 2 })],
    )
    expect(rows[0].changed).toEqual(['qty_basis', 'loss_pct', 'supplied_by'])
    expect(summary.byField).toMatchObject({ loss_pct: 1, qty_basis: 1, supplied_by: 1, qty: 0 })
  })

  it('matches two lines with the same role and code by order', () => {
    const before = [line({ line_no: 1, qty: 1 }), line({ line_no: 2, qty: 2 })]
    const after = [line({ line_no: 1, qty: 1 }), line({ line_no: 2, qty: 3 })]
    const { rows, summary } = diffBomLines(before, after)
    expect(summary).toMatchObject({ same: 1, changed: 1, added: 0, removed: 0 })
    expect(rows[1].before?.qty).toBe(2)
  })

  it('an extra duplicate becomes an added line', () => {
    const { summary } = diffBomLines([line({ line_no: 1 })], [line({ line_no: 1 }), line({ line_no: 2 })])
    expect(summary).toMatchObject({ same: 1, added: 1 })
  })

  it('changing the component is a Removed plus an Added, not a change', () => {
    const { summary } = diffBomLines([line({ component_id: 1 })], [line({ component_id: 2 })])
    expect(summary).toMatchObject({ added: 1, removed: 1, changed: 0 })
  })

  it('matches lines without a code by normalized description', () => {
    const a = line({ component_id: null, component_text: ' Nhãn  Phụ ' })
    const b = line({ component_id: null, component_text: 'nhãn phụ', qty: 5 })
    expect(lineMatchKey(a)).toBe(lineMatchKey(b))
    expect(diffBomLines([a], [b]).summary.changed).toBe(1)
  })

  it('same code under a different role is not the same line', () => {
    const { summary } = diffBomLines([line({ line_role: 1 })], [line({ line_role: 2 })])
    expect(summary).toMatchObject({ added: 1, removed: 1 })
  })

  it('handles an empty side: all added, all removed, both empty', () => {
    const rows = [line(), line({ component_id: 99 })]
    expect(diffBomLines([], rows).summary).toMatchObject({ added: 2, removed: 0 })
    expect(diffBomLines(rows, []).summary).toMatchObject({ added: 0, removed: 2 })
    expect(diffBomLines([], []).rows).toEqual([])
  })

  it('stays correct and fast for 100 lines with one change in the middle', () => {
    const before = Array.from({ length: 100 }, (_, i) => line({ line_no: i + 1, component_id: 1000 + i }))
    const after = before.map((l, i) => ({ ...l, qty: i === 50 ? 9 : l.qty }))
    const { rows, summary } = diffBomLines(before, after)
    expect(summary).toMatchObject({ changed: 1, same: 99 })
    expect(rows).toHaveLength(100)
  })

  it('puts a removed line before the new line with the same number', () => {
    const { rows } = diffBomLines([line({ line_no: 1, component_id: 1 })], [line({ line_no: 1, component_id: 2 })])
    expect(rows.map((r) => r.kind)).toEqual(['removed', 'added'])
  })
})

describe('density and note (N1, N3)', () => {
  it('density only change is reported on the density field with old and new decimal text', () => {
    const { rows, summary } = diffBomLines([line({ density: '1' })], [line({ density: '1.2' })])
    expect(rows[0].kind).toBe('changed')
    expect(rows[0].changed).toEqual(['density'])
    expect(summary.byField.density).toBe(1)
  })

  it('header note keeps the original case for display and a case-only change is reported', () => {
    const changes = diffBomHeader(head({ note: 'Giao hàng gấp' }), head({ note: 'Giao hàng GẤP' }))
    expect(changes).toEqual([{ field: 'note', label: 'Ghi chú', before: 'Giao hàng gấp', after: 'Giao hàng GẤP' }])
  })

  it('line note case-only change is a change, extra spaces are not', () => {
    expect(diffBomLines([line({ note: 'a b' })], [line({ note: 'A b' })]).rows[0].changed).toEqual(['note'])
    expect(diffBomLines([line({ note: 'a b' })], [line({ note: '  a   b ' })]).rows[0].kind).toBe('same')
  })
})

describe('diffBomHeader', () => {
  it('lists only the fields that differ, with formatted numbers', () => {
    const changes = diffBomHeader(head({ carton_qty: 24, note: 'a' }), head({ carton_qty: 30, note: 'a' }))
    expect(changes).toEqual([{ field: 'carton_qty', label: 'Quy cách thùng', before: '24', after: '30' }])
    //  Quy cách 0 là chưa khai, ngày hiện kiểu Việt Nam (duoc-CR-917).
    const more = diffBomHeader(head({ carton_qty: 0, valid_from: null }), head({ carton_qty: 12, valid_from: '2026-12-01' }))
    expect(more.map((c) => [c.before, c.after])).toEqual([['', '12'], ['', '01/12/2026']])
  })

  it('treats a missing processor as in-house and flags a change to a named one', () => {
    const changes = diffBomHeader(head(), head({ processor_name: 'Nơi A' }))
    expect(changes[0]).toMatchObject({ label: 'Làm tại', before: 'Làm trong nhà', after: 'Nơi A' })
  })

  it('diffBoms returns an empty header for identical heads', () => {
    expect(diffBoms({ ...head(), lines: [] }, { ...head(), lines: [] }).header).toEqual([])
  })
})
