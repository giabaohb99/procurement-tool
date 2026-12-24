import { describe, expect, it } from 'vitest'

import type { Attribute } from '../types/attribute'
import type { Unit } from '../types/unit'
import { buildVariantRows, countVariants, findVariantProblem, type VariantState } from './product-variants'

const option = (id: number, label: string) => ({ id, attribute_id: 0, code: '', label, sort_order: 0, is_active: true })
const attribute = (id: number, code: string, data_type: number, options: ReturnType<typeof option>[] = []) =>
  ({ id, code, name: code, data_type, unit_id: data_type === 2 ? 1 : null, unit_name: data_type === 2 ? 'ML' : '', options }) as unknown as Attribute
const attributes = [attribute(1, 'mau_sac', 4, [option(11, 'Trắng'), option(12, 'Đỏ')]), attribute(2, 'dung_tich', 2), attribute(3, 'mep_dan', 2)]
const units = [{ id: 1, name: 'ML', factor_to_base: '1' }] as unknown as Unit[]
const red = { optionId: 12 }
const white = { optionId: 11 }
const num = (number: number) => ({ number, unitId: 1 })
const makeState = (over: Partial<VariantState> = {}): VariantState => ({
  axes: [{ attributeId: 1, drafts: [white, red] }, { attributeId: 2, drafts: [num(500), num(1000)] }], baseName: '', edits: {}, removed: [], ...over,
})
const codes = ['A1', 'A2', 'A3', 'A4']
const makeRows = (state: VariantState, itemGroup = 'Chai', given = codes) => buildVariantRows(state, { attributes, units, itemGroup, shared: {}, codes: given })

describe('buildVariantRows', () => {
  it('multiplies the values, naming and numbering every row', () => {
    const rows = makeRows(makeState())
    expect(rows.map((r) => [r.label, r.code, r.name])).toEqual([
      ['Trắng, 500 ML', 'A1', 'Chai 500ml trắng'], ['Trắng, 1.000 ML', 'A2', 'Chai 1000ml trắng'],
      ['Đỏ, 500 ML', 'A3', 'Chai 500ml đỏ'], ['Đỏ, 1.000 ML', 'A4', 'Chai 1000ml đỏ'],
    ])
    expect(rows[0]?.drafts).toEqual({ 1: white, 2: num(500) })
  })

  it('closes the code gap after a row is dropped but keeps what was typed by hand', () => {
    const [first, second] = makeRows(makeState())
    const rows = makeRows(makeState({ removed: [first?.key ?? ''], edits: { [second?.key ?? '']: { name: 'Tên riêng' } } }))
    expect(rows.map((r) => r.code)).toEqual(['A1', 'A2', 'A3'])
    expect(rows[0]?.name).toBe('Tên riêng')
  })

  it('counts on from the code typed above when the server has no suggestion', () => {
    const state = makeState()
    const key = makeRows(state)[1]?.key ?? ''
    expect(makeRows({ ...state, edits: { [key]: { code: 'CHT0099' } } }, 'Chai', []).map((r) => r.code)).toEqual(['', 'CHT0099', 'CHT0100', 'CHT0101'])
    expect(makeRows({ ...state, edits: { [key]: { code: 'CHT' } } }, 'Chai', []).map((r) => r.code)).toEqual(['', 'CHT', '', ''])
  })

  it('adds the difference to the name when the pattern has no place for it or there is no pattern', () => {
    const split = [{ attributeId: 3, drafts: [num(5), num(7)] }]
    const shared = { 1: white, 2: num(500) }
    const rows = buildVariantRows(makeState({ axes: split }), { attributes, units, itemGroup: 'Chai', shared, codes })
    expect(rows.map((r) => r.name)).toEqual(['Chai 500ml trắng 5 ML', 'Chai 500ml trắng 7 ML'])
    expect(makeRows(makeState({ axes: split, baseName: 'Nhãn IDA' }), 'Nhãn').map((r) => r.name)).toEqual(['Nhãn IDA 5 ML', 'Nhãn IDA 7 ML'])
    expect(makeRows(makeState({ axes: split }), 'Nhãn').map((r) => r.name)).toEqual(['', ''])
  })

  it('ignores an axis without values and never makes a table over the limit', () => {
    expect(makeRows(makeState({ axes: [{ attributeId: 1, drafts: [red] }, { attributeId: 2, drafts: [] }] }))).toHaveLength(1)
    const big = makeState({ axes: [{ attributeId: 1, drafts: [white, red] }, { attributeId: 2, drafts: Array.from({ length: 16 }, (_, i) => num(i + 1)) }] })
    expect(countVariants(big)).toBe(32)
    expect(makeRows(big)).toEqual([])
    expect(findVariantProblem(big, [])).toContain('ra 32 mã')
  })
})

describe('findVariantProblem', () => {
  it('blocks empty tables, missing codes and names, and repeated codes', () => {
    const state = makeState()
    expect(findVariantProblem(makeState({ axes: [] }), [])).not.toBe('')
    expect(findVariantProblem(state, makeRows(state, 'Chai', ['A1']))).toContain('chưa có mã')
    expect(findVariantProblem(state, makeRows(state, 'Nhãn'))).toContain('chưa có tên')
    expect(findVariantProblem(state, makeRows(state, 'Chai', ['A1', 'A1', 'A2', 'A3']))).toContain('A1')
    expect(findVariantProblem(state, makeRows(state))).toBe('')
  })
})
