import { describe, expect, it } from 'vitest'

import type { BomLabelCheck } from '../types/bom-label-check'
import { buildBomLabelNotes, buildLabelFixRows, describeBomLabelProblem, resolveLabelReference } from './bom-label-notes'

const check = (patch: Partial<BomLabelCheck> = {}): BomLabelCheck => ({
  expected_names: ['Nhãn Alpha'], expected_labels: [{ line_id: 1, line_no: 3, component_id: 11, code: 'N1', name: 'Nhãn Alpha' }], expected_bom_code: 'B1', matching_bom_codes: ['B1'],
  items: [
    { id: 2, code: 'B2', status: 1, status_label: 'Nháp', problem: 'different', labels: [{ line_id: 5, line_no: 3, component_id: 12, code: 'N2', name: 'Nhãn Beta' }], can_fix_label: true },
    { id: 3, code: 'B3', status: 3, status_label: 'Hiệu lực', problem: 'missing', labels: [], can_fix_label: true },
  ],
  ...patch,
})
const line = (key: string, name: string, patch = {}) => ({ key, line_role: 3, component_id: name ? 9 : null, component_name: name, component_text: '', ...patch })
const notes = (c: BomLabelCheck | undefined, self: { id: number; code: string }, lines: ReturnType<typeof line>[]) => buildBomLabelNotes(c, self, lines, (l) => l.key)

describe('bom label notes', () => {
  it('describes each problem bom in the list and stays silent for the matching one', () => {
    expect(describeBomLabelProblem(check(), 2)).toContain('B1')
    expect(describeBomLabelProblem(check(), 3)).toBe('Chưa có dòng Nhãn')
    expect(describeBomLabelProblem(check(), 1)).toBeNull()
    expect(describeBomLabelProblem(undefined, 2)).toBeNull()
  })

  it('marks only the label line whose name differs, ignoring other roles', () => {
    const got = notes(check(), { id: 2, code: 'B2' }, [line('a', 'Nhãn Beta'), line('b', 'Nắp', { line_role: 2 })])
    expect([...got.byLine.keys()]).toEqual(['a'])
    expect(got.byLine.get('a')).toMatchObject({ wrong: true })
    expect(got.byLine.get('a')?.text).toContain('Nhãn Alpha (bản B1)')
  })

  it('clears as soon as the draft line gets the right name, whatever the case and spacing', () => {
    const got = notes(check(), { id: 2, code: 'B2' }, [line('a', '  nhãn   ALPHA ')])
    expect(got.byLine.size).toBe(0)
    expect(got.missing).toBeNull()
  })

  it('does not blame the standard bom for its own unchanged label, but does once it is changed', () => {
    expect(notes(check(), { id: 1, code: 'B1' }, [line('a', 'Nhãn Alpha')]).byLine.size).toBe(0)
    expect(notes(check({ matching_bom_codes: ['B1', 'B4'] }), { id: 1, code: 'B1' }, [line('a', 'Nhãn Gamma')]).byLine.get('a')?.text).toContain('bản B4')
  })

  it('a blank label row only gets a reminder of the name to use', () => {
    expect(notes(check(), { id: 9, code: 'NEW' }, [line('a', '')]).byLine.get('a')).toMatchObject({ wrong: false })
  })

  it('says so when there is no label line, or one of two labels is absent', () => {
    expect(notes(check(), { id: 3, code: 'B3' }, []).missing).toContain('chưa có dòng Nhãn')
    const two = check({ expected_names: ['Mặt trước', 'Mặt sau'] })
    const got = notes(two, { id: 2, code: 'B2' }, [line('a', 'Mặt trước')])
    expect(got.byLine.size).toBe(0)
    expect(got.missing).toContain('Mặt sau')
  })

  it('has nothing to compare with when this is the only bom that has a label', () => {
    const only = check({ items: [] })
    expect(resolveLabelReference(only, 'B1')).toBeNull()
    expect(notes(only, { id: 1, code: 'B1' }, [line('a', 'Tên mới bất kỳ')])).toMatchObject({ missing: null })
    expect(resolveLabelReference(only)).toMatchObject({ code: 'B1' })
    expect(notes(undefined, { id: 1, code: 'B1' }, [line('a', 'x')]).byLine.size).toBe(0)
  })

  it('prefills the right code when a label can be fixed in place', () => {
    expect(buildLabelFixRows(check(), 2)).toMatchObject([{ lineId: 5, componentId: 11, label: 'N1 · Nhãn Alpha' }])
    expect(buildLabelFixRows(check(), 3)).toMatchObject([{ lineId: null, componentId: 11 }])
    expect(buildLabelFixRows(check({ expected_labels: [] }), 3)).toMatchObject([{ lineId: null, componentId: null }])
    const used = check().items.map((b) => ({ ...b, can_fix_label: false }))
    expect(buildLabelFixRows(check({ items: used }), 2)).toBeNull()
    expect(buildLabelFixRows(check(), 1)).toBeNull()
  })

  it('keeps a front label that already matches and only swaps the wrong one', () => {
    const l = (line_id: number, component_id: number, name: string) => ({ line_id, line_no: line_id, component_id, code: `N${component_id}`, name })
    const two = check({
      expected_labels: [l(1, 11, 'Mặt trước'), l(2, 12, 'Mặt sau')],
      items: [{ id: 2, code: 'B2', status: 3, status_label: 'Hiệu lực', problem: 'different', labels: [l(7, 13, 'Mặt lạ'), l(8, 21, 'mặt TRƯỚC')], can_fix_label: true }],
    })
    expect(buildLabelFixRows(two, 2)?.map((r) => [r.lineId, r.componentId])).toEqual([[7, 12], [8, 21]])
  })
})
