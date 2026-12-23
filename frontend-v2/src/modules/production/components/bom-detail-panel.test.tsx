import { render, screen, within } from '@testing-library/react'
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
const costQuery = vi.hoisted(() => vi.fn())
vi.mock('../hooks/use-bom-cost', () => ({
  useBomCost: (_id: number, opts: { enabled: boolean }) => {
    costQuery(opts.enabled)
    return { data: undefined, error: null, refetch: vi.fn() }
  },
}))
vi.mock('./bom-action-bar', () => ({ BomActionBar: () => null }))
vi.mock('./bom-lines-table', () => ({ BomLinesTable: () => <div>bảng dòng</div> }))
vi.mock('./bom-cost-panel', () => ({ BomCostPanel: ({ canEditFees }: { canEditFees: boolean }) => <div>khối giá thành {String(canEditFees)}</div> }))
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
  vi.stubGlobal('IntersectionObserver', class { observe() {} disconnect() {} })
  state.perms = new Set(['bom.read'])
  state.bom = bom([9])
  state.timing.mockReset().mockReturnValue(true)
})

describe('BomDetailPanel: thanh phân đoạn (duoc-CR-839)', () => {
  const labels = () => within(screen.getByRole('navigation')).getAllByRole('button').map((b) => b.textContent)

  it('vai chỉ xem: không có mục Ai đã xem', () => {
    render(<BomDetailPanel bomId={7} mode="page" />)
    expect(labels()).toEqual(['Thông tin', 'Dòng thành phần', 'Tính vật tư', 'Lịch sử'])
  })

  it('vai có bom.approve: có thêm mục Ai đã xem, đúng thứ tự trang', () => {
    state.perms = new Set(['bom.read', 'bom.approve'])
    render(<BomDetailPanel bomId={7} mode="page" />)
    expect(labels()).toEqual(['Thông tin', 'Dòng thành phần', 'Tính vật tư', 'Ai đã xem', 'Lịch sử'])
    for (const id of ['bom-sec-info', 'bom-sec-lines', 'bom-sec-explode', 'bom-sec-views', 'bom-sec-history']) expect(document.getElementById(id)).not.toBeNull()
  })

  it('giá thành chỉ gắn khi có bom_cost.read; bản hết hiệu lực không sửa được phí', () => {
    const { unmount } = render(<BomDetailPanel bomId={7} mode="page" />)
    expect(screen.queryByText(/khối giá thành/)).toBeNull()
    expect(costQuery).toHaveBeenLastCalledWith(false)
    unmount()
    state.perms = new Set(['bom.read', 'bom_cost.read', 'bom_cost.write'])
    const view = render(<BomDetailPanel bomId={7} mode="page" />)
    expect(labels()).toEqual(['Thông tin', 'Dòng thành phần', 'Giá thành', 'Tính vật tư', 'Lịch sử'])
    expect(screen.getByText('khối giá thành true')).toBeInTheDocument()
    expect(costQuery).toHaveBeenLastCalledWith(true)
    view.unmount()
    state.bom = { ...bom([9]), status: 4 }
    render(<BomDetailPanel bomId={7} mode="page" />)
    expect(screen.getByText('khối giá thành false')).toBeInTheDocument()
  })

  it('bản 0 dòng: bỏ Dòng thành phần và Tính vật tư, còn hai phần nên không vẽ thanh', () => {
    state.bom = bom([])
    render(<BomDetailPanel bomId={7} mode="page" />)
    expect(screen.queryByRole('navigation')).toBeNull()
  })

  it('trong tab của mã không có thanh phân đoạn', () => {
    render(<BomDetailPanel bomId={7} mode="tab" />)
    expect(screen.queryByRole('navigation')).toBeNull()
  })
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
    expect(screen.getByText(/Lượt xem công thức của bạn được ghi lại/)).toBeTruthy()
    unmount()
    state.timing.mockReturnValue(false)
    render(<BomDetailPanel bomId={7} />)
    expect(screen.queryByText(/Lượt xem công thức của bạn được ghi lại/)).toBeNull()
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
