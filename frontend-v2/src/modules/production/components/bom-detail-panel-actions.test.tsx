import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail, BomLine, BomSummary } from '../types/bom'
import { BomDetailPanel } from './bom-detail-panel'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  detail: null as unknown,
  detailIds: [] as Array<number | null>,
  explode: vi.fn(),
  activate: vi.fn(),
  retire: vi.fn(),
  confirm: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-boms', () => ({
  useBom: (id: number | null) => {
    state.detailIds.push(id)
    return { data: state.detail, isLoading: false, isError: false, refetch: vi.fn() }
  },
  useBomLifecycle: () => ({
    activate: { isPending: false, mutateAsync: state.activate },
    setDefault: { isPending: false, mutateAsync: vi.fn() },
    retire: { isPending: false, mutateAsync: state.retire },
  }),
}))
vi.mock('../hooks/use-bom-explode', () => ({
  useBomExplode: () => ({ isPending: false, data: undefined, mutateAsync: state.explode }),
}))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('./product-history-timeline', () => ({ ProductHistoryTimeline: () => <div>khối lịch sử</div> }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn() } }))

const summary = (patch: Partial<BomSummary> = {}): BomSummary =>
  ({
    id: 1, code: 'BDM_X_01', product_id: 7, product_code: 'X', product_name: 'Sản phẩm X', version_no: 1,
    replaces_bom_id: null, status: 3, status_label: 'Hiệu lực', is_default: true, processor_id: null,
    processor_name: '', carton_qty: '24.000000', box_qty: 0, base_qty: '1', base_unit_id: 1, base_unit_name: 'chai',
    density: null, purpose: 1, purpose_label: 'Nội bộ', company_id: null, company_name: '', valid_from: null,
    valid_to: null, note: '', line_count: 2, unnamed_line_count: 1, created_at: '', updated_at: '', ...patch,
  }) as BomSummary

const line = (patch: Partial<BomLine> = {}): BomLine =>
  ({
    id: 1, bom_id: 1, line_no: 1, line_role: 9, line_role_label: 'Nguyên liệu', component_id: 8, component_code: 'NL-1',
    component_name: 'Nguyên liệu một', component_text: '', component_bom_id: null, qty: '0.123456', qty_basis: 1,
    qty_basis_label: 'Theo đơn vị đầu ra', unit_id: 1, unit_name: 'kg', density: null, loss_pct: '2',
    supplied_by: 1, supplied_by_label: 'Bên mình', same_as_product_id: null, note: '', ...patch,
  }) as BomLine

const detail = (patch: Partial<BomDetail> = {}): BomDetail => ({
  ...summary(),
  lines: [line(), line({ id: 2, line_no: 2, line_role_label: 'Ruột (bán thành phẩm)', component_id: 9, component_code: 'BTP-7', component_bom_id: 55 }), line({ id: 3, line_no: 3, line_role_label: 'Nhãn', component_id: null, component_code: '', component_name: '', component_text: 'Nhãn tạm' })],
  warnings: [{ code: 'x', message: 'Thiếu bao bì chứa' }, { code: 'y', message: 'đơn vị lệch', line_no: 2 }],
  ...patch,
})

const renderPanel = () =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/production/boms/1']}>
        <BomDetailPanel bomId={1} />
      </MemoryRouter>
    </QueryClientProvider>,
  )

describe('BomDetailPanel: vòng đời và tính vật tư', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    state.perms = new Set(['bom.read'])
    state.detail = detail()
    state.detailIds = []
    state.confirm.mockResolvedValue(true)
  })

  it('mở bản: hiện dòng, cảnh báo, không gọi bung', () => {
    renderPanel()
    expect(new Set(state.detailIds)).toEqual(new Set([1]))
    expect(screen.getByText('Thiếu bao bì chứa')).toBeInTheDocument()
    expect(screen.getByText('Dòng 2: đơn vị lệch')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /BTP-7/ })).toHaveAttribute('href', '/production/boms/55')
    expect(screen.getByText(/Nhãn tạm/)).toBeInTheDocument()
    expect(state.explode).not.toHaveBeenCalled()
  })

  it('số lượng giữ đủ chữ số lẻ', () => {
    renderPanel()
    expect(screen.getAllByText(/0,123456 kg/).length).toBeGreaterThan(0)
  })

  it('thiếu bom.approve thì không có nút vòng đời', () => {
    renderPanel()
    expect(screen.queryByRole('button', { name: 'Hết hiệu lực' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Xuất Excel' })).not.toBeInTheDocument()
  })

  it('bản thay ở trạng thái Nháp: Lên hiệu lực hỏi nói rõ bản cũ hết hiệu lực', async () => {
    state.perms = new Set(['bom.read', 'bom.approve'])
    state.detail = detail({ id: 2, version_no: 2, status: 1, status_label: 'Nháp', is_default: false, replaces_bom_id: 1 })
    renderPanel()
    const button = screen.getByRole('button', { name: 'Lên hiệu lực' })
    fireEvent.click(button)
    fireEvent.click(button)
    await waitFor(() => expect(state.activate).toHaveBeenCalledTimes(1))
    expect(state.confirm.mock.calls[0][0]).toMatchObject({ message: expect.stringContaining('bản cũ sẽ hết hiệu lực') })
  })

  it('Chờ duyệt cũng có Lên hiệu lực', () => {
    state.perms = new Set(['bom.read', 'bom.approve'])
    state.detail = detail({ status: 2, status_label: 'Chờ duyệt', is_default: false })
    renderPanel()
    expect(screen.getByRole('button', { name: 'Lên hiệu lực' })).toBeInTheDocument()
  })

  it('Hết hiệu lực (trong menu ba chấm): lý do trống không gửi được, lý do bị chặn ở 200 ký tự', async () => {
    state.perms = new Set(['bom.read', 'bom.approve'])
    renderPanel()
    expect(screen.queryByRole('button', { name: 'Hết hiệu lực' })).not.toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Thao tác khác' }))
    await userEvent.click(await screen.findByRole('menuitem', { name: /Hết hiệu lực/ }))
    const dialog = await screen.findByRole('dialog')
    const confirmButton = Array.from(dialog.querySelectorAll('button')).find((b) => b.textContent === 'Hết hiệu lực') as HTMLButtonElement
    expect(confirmButton).toBeDisabled()
    expect(screen.getByRole('textbox')).toHaveAttribute('maxlength', '200')
  })

  it('tính chỉ chạy khi bấm, một tầng gửi levels=1', async () => {
    state.explode.mockResolvedValue({ lines: [], warnings: [] })
    renderPanel()
    expect(state.explode).not.toHaveBeenCalled()
    fireEvent.click(screen.getByRole('button', { name: 'Tính' }))
    await waitFor(() => expect(state.explode).toHaveBeenCalledTimes(1))
    expect(state.explode.mock.calls[0][0]).toMatchObject({ id: 1, body: { qty: 1, levels: 1 } })
  })

})
