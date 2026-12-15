import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail } from '../types/bom'
import { BomDetailPanel } from './bom-detail-panel'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  bom: null as unknown,
  timing: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-boms', () => ({
  useBom: () => ({ data: state.bom, isLoading: false, isError: false, refetch: vi.fn() }),
}))
vi.mock('../hooks/use-formula-view-timing', () => ({
  hasFormulaLines: (lines: Array<{ line_role: number }>) => lines.some((l) => l.line_role === 9 || l.line_role === 10),
  useFormulaViewTiming: (...a: unknown[]) => state.timing(...a),
}))
vi.mock('./bom-lifecycle-actions', () => ({ BomLifecycleActions: () => null }))
vi.mock('./bom-edit-actions', () => ({ BomEditActions: () => null }))
vi.mock('./bom-lines-table', () => ({ BomLinesTable: () => <div>bảng dòng</div> }))
vi.mock('./bom-explode-panel', () => ({ BomExplodePanel: () => null }))
vi.mock('./product-history-timeline', () => ({ ProductHistoryTimeline: () => <div>khối lịch sử</div> }))
vi.mock('./bom-view-stats-panel', () => ({ BomViewStatsPanel: ({ bomId }: { bomId: number }) => <div>khối ai xem {bomId}</div> }))

const bom = (roles: number[]) =>
  ({
    id: 7, code: 'BDM_X_01', version_no: 1, status: 3, status_label: 'Hiệu lực', is_default: false, processor_name: '',
    purpose_label: 'Nội bộ', company_name: '', carton_qty: 0, box_qty: 0, base_qty: 0, base_unit_name: '', density: 0,
    valid_from: null, valid_to: null, note: '', warnings: [],
    lines: roles.map((line_role, i) => ({ id: i, line_role })),
  }) as unknown as BomDetail

beforeEach(() => {
  state.perms = new Set(['bom.read'])
  state.bom = bom([9])
  state.timing.mockReset().mockReturnValue(true)
})

describe('BomDetailPanel: đo thời lượng xem công thức', () => {
  it('gắn bộ đo theo id bản và việc có dòng công thức', () => {
    render(<BomDetailPanel bomId={7} />)
    expect(state.timing).toHaveBeenCalledWith(7, true)
    state.bom = bom([2, 8])
    render(<BomDetailPanel bomId={7} />)
    expect(state.timing).toHaveBeenLastCalledWith(7, false)
  })

  it('đang đo thì hiện dòng thông báo; không đo (cờ tắt, thiếu quyền, bản không công thức) thì không', () => {
    const { unmount } = render(<BomDetailPanel bomId={7} />)
    expect(screen.getByText(/Hệ thống ghi lại bạn mở công thức/)).toBeTruthy()
    unmount()
    state.timing.mockReturnValue(false)
    render(<BomDetailPanel bomId={7} />)
    expect(screen.queryByText(/Hệ thống ghi lại bạn mở công thức/)).toBeNull()
  })

  it('người chỉ có bom.read không thấy khối Ai đã xem bản này', () => {
    render(<BomDetailPanel bomId={7} />)
    expect(screen.queryByText(/khối ai xem/)).toBeNull()
  })

  it('người có bom.approve thấy khối, đúng bản', () => {
    state.perms = new Set(['bom.read', 'bom.approve'])
    render(<BomDetailPanel bomId={7} />)
    expect(screen.getByText('khối ai xem 7')).toBeTruthy()
  })
})
