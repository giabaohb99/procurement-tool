import { describe, expect, it } from 'vitest'

import type { BomDetail, BomLine } from '../types/bom'
import {
  type BomDraft, areLinesChanged, buildLinesPayload, diffHeader, draftFromBom, emptyLine, isBlankLine, isDraftDirty,
  keptLines, lineFromServer,
} from './bom-draft'

const serverLine = (patch: Partial<BomLine> = {}): BomLine =>
  ({
    id: 11, bom_id: 1, line_no: 1, line_role: 9, line_role_label: 'Nguyên liệu', component_id: 8, component_code: 'NL-1', component_name: 'Nguyên liệu một',
    component_text: '', component_bom_id: null, qty: 0.5, qty_basis: 1, qty_basis_label: '', unit_id: 3, unit_name: 'kg', density: null, loss_pct: 2,
    supplied_by: 1, supplied_by_label: '', same_as_product_id: null, note: '', ...patch,
  }) as BomLine

const detail = (lines: BomLine[] = [serverLine()], patch: Partial<BomDetail> = {}): BomDetail =>
  ({
    id: 1, code: 'BDM_X_01', product_id: 7, version_no: 1, replaces_bom_id: null, status: 1, processor_id: null, carton_qty: '24.000000', box_qty: 0,
    base_qty: 1, base_unit_id: 3, density: null, purpose: 1, company_id: null, valid_from: null, valid_to: null, note: '', lines, warnings: [],
    lines_signature: 'abc', ...patch,
  }) as BomDetail

const PAYLOAD_KEYS = ['component_bom_id', 'component_id', 'component_text', 'density', 'id', 'line_no', 'line_role', 'loss_pct', 'note', 'qty', 'qty_basis', 'same_as_product_id', 'supplied_by', 'unit_id']

describe('draftFromBom', () => {
  it('turns server numbers (0.1, 1e-7 style JSON numbers) into canonical strings and keeps null as null', () => {
    const draft = draftFromBom(detail([serverLine({ qty: 0.1, density: null, loss_pct: 0 })]))
    expect(draft.lines[0].qty).toBe('0.1')
    expect(draft.lines[0].density).toBeNull()
    //  Số 0 là 0, KHÔNG phải trống.
    expect(draft.lines[0].loss_pct).toBe('0')
    expect(draft.header.carton_qty).toBe(24)
  })
  it('gives five blank starter lines (roles 1 to 5, carton roles per carton) to an empty bom', () => {
    const lines = draftFromBom(detail([])).lines
    expect(lines.map((l) => l.line_role)).toEqual([1, 2, 3, 4, 5])
    expect(lines.map((l) => l.qty_basis)).toEqual([1, 1, 1, 2, 2])
    expect(lines.every(isBlankLine)).toBe(true)
  })
})

describe('buildLinesPayload', () => {
  it('always sends exactly the 14 keys for every line, line_no = position, blanks dropped', () => {
    const lines = [emptyLine(), lineFromServer(serverLine()), emptyLine()]
    const payload = buildLinesPayload(lines)
    expect(payload).toHaveLength(1)
    expect(Object.keys(payload[0]).sort()).toEqual(PAYLOAD_KEYS)
    expect(payload[0].line_no).toBe(1)
    expect(payload[0]).not.toHaveProperty('component_code')
  })
  it('does not send a pin for a line without a component and clears text when a component is chosen', () => {
    const l = { ...lineFromServer(serverLine()), component_text: 'cũ', component_bom_id: 5 }
    expect(buildLinesPayload([l])[0].component_text).toBe('')
    const free = { ...emptyLine(), component_text: ' Nhãn ', component_bom_id: 9 }
    const p = buildLinesPayload([free])[0]
    expect(p.component_text).toBe('Nhãn')
    expect(p.component_bom_id).toBeNull()
  })
  it('keeps a typed-but-incomplete line (qty only) so validation can flag it instead of silently dropping it', () => {
    expect(isBlankLine({ ...emptyLine(), qty: '1' })).toBe(false)
    expect(keptLines([{ ...emptyLine(), qty: '1' }])).toHaveLength(1)
  })
})

describe('dirty detection by value', () => {
  it('opening a bom with 0.1, 1.0, 0.000001 and not touching it is NOT dirty', () => {
    const bom = detail([serverLine({ qty: 0.1, loss_pct: 1.0 }), serverLine({ id: 12, line_no: 2, qty: 0.000001 })])
    const base: BomDraft = { header: draftFromBom(bom).header, lines: bom.lines.map(lineFromServer) }
    expect(isDraftDirty(base, draftFromBom(bom))).toBe(false)
  })
  it('untouched new bom (starter blank lines) is not dirty', () => {
    const bom = detail([])
    const base: BomDraft = { header: draftFromBom(bom).header, lines: [] }
    expect(isDraftDirty(base, draftFromBom(bom))).toBe(false)
  })
  it('detects changed value, reorder, removal and added line', () => {
    const a = lineFromServer(serverLine())
    const b = lineFromServer(serverLine({ id: 12, line_no: 2 }))
    expect(areLinesChanged([a, b], [b, a])).toBe(true)
    expect(areLinesChanged([a, b], [a])).toBe(true)
    expect(areLinesChanged([a], [a, { ...emptyLine(), component_text: 'x', qty: '1' }])).toBe(true)
    expect(areLinesChanged([a], [{ ...a, qty: '0.5000' as string }])).toBe(false)
    expect(areLinesChanged([a], [{ ...a, qty: '0.6' }])).toBe(true)
    //  Trống khác 0.
    expect(areLinesChanged([{ ...a, loss_pct: null }], [{ ...a, loss_pct: '0' }])).toBe(true)
  })
  it('diffHeader returns only changed keys and compares decimals by value', () => {
    const base = draftFromBom(detail([])).header
    expect(diffHeader(base, { ...base })).toEqual({})
    expect(diffHeader(base, { ...base, base_qty: '1.0000', note: 'n' })).toEqual({ note: 'n' })
    expect(diffHeader(base, { ...base, density: '0' })).toEqual({ density: '0' })
  })
})
