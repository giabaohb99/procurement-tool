import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomListParams, BomSummary } from '../types/bom'
import { ProductBomTab } from './product-bom-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  items: [] as unknown[],
  labels: undefined as unknown,
  total: 0,
  remove: vi.fn(),
  confirm: vi.fn(),
  calls: [] as Array<{ params: Record<string, unknown>; enabled: boolean }>,
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-bom-list', () => ({
  useBomList: (params: BomListParams, enabled: boolean) => {
    state.calls.push({ params: { ...params }, enabled })
    return { data: { items: state.items, total: state.total }, isLoading: false, isError: false, isFetching: false, refetch: vi.fn() }
  },
}))
vi.mock('../api/bom-api', () => ({ bomApi: { remove: (id: number) => state.remove(id) } }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('../hooks/use-boms', async (orig) => ({ ...(await orig<Record<string, unknown>>()), useProductBoms: () => ({ data: undefined }) }))
vi.mock('../hooks/use-bom-label-check', () => ({ useBomLabelCheck: () => ({ data: state.labels }) }))
vi.mock('../hooks/use-legal-ref-options', () => ({ useLegalProcessorOptions: () => ({ options: [] }) }))
vi.mock('../hooks/use-waste-sets', () => ({ useWasteSets: () => ({ data: [], isLoading: false, isError: false }) }))
vi.mock('./bom-create-dialog', () => ({ BomCreateDialog: ({ open }: { open: boolean }) => (open ? <div role="dialog">hộp lập bản</div> : null) }))

const bom = (patch: Partial<BomSummary> = {}): BomSummary =>
  ({
    id: 1, code: 'BDM_X_01', product_id: 7, product_code: 'X', product_name: 'Sản phẩm X', version_no: 1, replaces_bom_id: null,
    status: 3, status_label: 'Hiệu lực', is_default: true, processor_id: null, processor_name: '', carton_qty: '24', base_unit_name: 'chai',
    purpose: 1, purpose_label: 'Nội bộ', valid_from: null, valid_to: null, line_count: 5, unnamed_line_count: 0, created_at: '', updated_at: '', ...patch,
  }) as BomSummary

function Where() {
  const { pathname, search } = useLocation()
  return <output data-testid="where">{pathname + search}</output>
}

const renderTab = (url = '/p?tab=bom') =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[url]}>
        <ProductBomTab productId={7} />
        <Where />
      </MemoryRouter>
    </QueryClientProvider>,
  )

describe('ProductBomTab', () => {
  beforeEach(() => {
    localStorage.clear()
    state.perms = new Set(['bom.read'])
    state.items = [bom({ id: 2, code: 'BDM_X_02', version_no: 2, status: 1, status_label: 'Nháp', is_default: false, unnamed_line_count: 3 }), bom()]
    state.total = 2
    state.labels = undefined
    state.calls = []
    state.remove.mockReset().mockResolvedValue(null)
    state.confirm.mockReset().mockResolvedValue(true)
  })

  it('flags the bom whose label differs right on its row, with no separate warning box', () => {
    state.labels = { expected_names: ['Nhãn A'], expected_bom_code: 'BDM_X_01', matching_bom_codes: ['BDM_X_01'], items: [{ id: 2, code: 'BDM_X_02', status: 1, status_label: 'Nháp', problem: 'different', labels: [] }] }
    renderTab()
    expect(screen.getByRole('row', { name: /BDM_X_02/ })).toHaveTextContent('Nhãn khác tên với bản BDM_X_01')
    expect(screen.getAllByText(/Nhãn khác tên/)).toHaveLength(1)
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('lists every version of this product, newest first, without the product columns', () => {
    renderTab()
    expect(state.calls[0]).toMatchObject({ enabled: true, params: { product_id: 7, page: 1, sort_by: 'version_no', sort_dir: 'desc' } })
    expect(screen.getByRole('row', { name: /BDM_X_02/ })).toHaveTextContent('Nháp')
    expect(within(screen.getByRole('row', { name: /BDM_X_01/ })).getByText('Mặc định')).toBeInTheDocument()
    expect(screen.queryByText('Mã sản phẩm')).toBeNull()
    for (const name of ['Bản mặc định', 'Mục đích', 'Quy cách thùng', 'Dòng chưa có mã', 'Hiệu lực đến', 'Thao tác']) expect(screen.getByRole('columnheader', { name: new RegExp(name) })).toBeInTheDocument()
    expect(screen.getByRole('row', { name: /BDM_X_02/ }).querySelector('[data-column-key="unnamed_line_count"]')).toHaveTextContent('3')
  })

  it('opens the version page when a row is clicked', async () => {
    renderTab()
    await userEvent.click(screen.getByText('BDM_X_02'))
    expect(screen.getByTestId('where')).toHaveTextContent('/production/boms/2')
  })

  it('compares two ticked versions without opening either of them', async () => {
    renderTab()
    await userEvent.click(screen.getByRole('checkbox', { name: /BDM_X_01/ }))
    expect(screen.getByTestId('where')).toHaveTextContent('/p?tab=bom')
    expect(screen.getByRole('button', { name: /So hai bản/ })).toBeDisabled()
    await userEvent.click(screen.getByRole('checkbox', { name: /BDM_X_02/ }))
    expect(screen.getByRole('button', { name: /So hai bản/ })).toBeEnabled()
  })

  const openMenu = (code: string) => userEvent.click(screen.getByRole('button', { name: `Thao tác bản ${code}` }))
  const menuNames = () => screen.getAllByRole('menuitem').map((m) => m.textContent?.trim())

  it('offers different actions for a draft and for an active version', async () => {
    state.perms = new Set(['read', 'write', 'create', 'delete', 'approve', 'print', 'export'].map((a) => `bom.${a}`))
    renderTab()
    await openMenu('BDM_X_02')
    expect(menuNames()).toEqual(['Xem chi tiết', 'Sửa', 'Nhân bản', 'Đổi sang Hiệu lực', 'In phiếu', 'Xuất Excel', 'Xóa nháp'])
    await userEvent.keyboard('{Escape}')
    await openMenu('BDM_X_01')
    expect(menuNames()).toEqual(['Xem chi tiết', 'Lập bản sửa', 'Nhân bản', 'In phiếu', 'Xuất Excel', 'Đổi sang Hết hiệu lực'])
  })

  it('an author without the right has no status item on a draft or an active version', async () => {
    state.perms = new Set(['read', 'write', 'create', 'delete'].map((a) => `bom.${a}`))
    renderTab()
    await openMenu('BDM_X_02')
    expect(menuNames()).toEqual(['Xem chi tiết', 'Sửa', 'Nhân bản', 'Xóa nháp'])
    await userEvent.keyboard('{Escape}')
    await openMenu('BDM_X_01')
    expect(menuNames()).toEqual(['Xem chi tiết', 'Lập bản sửa', 'Nhân bản'])
  })

  it('leaves a reader with nothing but opening the version', async () => {
    renderTab()
    await openMenu('BDM_X_02')
    expect(menuNames()).toEqual(['Xem chi tiết'])
  })

  //  Menu và hộp thoại nằm trong dòng bấm được: sự kiện nổi lên là mở nhầm trang bản.
  it('opens a dialog from the menu without opening the version page', async () => {
    state.perms.add('bom.approve')
    renderTab()
    await openMenu('BDM_X_01')
    await userEvent.click(screen.getByRole('menuitem', { name: 'Đổi sang Hết hiệu lực' }))
    await userEvent.click(within(await screen.findByRole('dialog')).getByRole('textbox'))
    expect(screen.getByTestId('where')).toHaveTextContent('/p?tab=bom')
  })

  it('deletes a draft only after asking, stays on the tab and unticks it', async () => {
    state.perms.add('bom.delete')
    state.confirm.mockResolvedValueOnce(false)
    renderTab()
    await userEvent.click(screen.getByRole('checkbox', { name: /BDM_X_02/ }))
    await openMenu('BDM_X_02')
    await userEvent.click(screen.getByRole('menuitem', { name: 'Xóa nháp' }))
    expect(state.remove).not.toHaveBeenCalled()
    await openMenu('BDM_X_02')
    await userEvent.click(screen.getByRole('menuitem', { name: 'Xóa nháp' }))
    await waitFor(() => expect(state.remove).toHaveBeenCalledWith(2))
    await waitFor(() => expect(screen.queryByRole('button', { name: /So hai bản/ })).toBeNull())
    expect(screen.getByTestId('where')).toHaveTextContent('/p?tab=bom')
  })

  it('keeps the tick when the server refuses the delete', async () => {
    state.perms.add('bom.delete')
    state.remove.mockRejectedValue(new Error('đang được ghim'))
    renderTab()
    await userEvent.click(screen.getByRole('checkbox', { name: /BDM_X_02/ }))
    await openMenu('BDM_X_02')
    await userEvent.click(screen.getByRole('menuitem', { name: 'Xóa nháp' }))
    await waitFor(() => expect(state.remove).toHaveBeenCalledTimes(1))
    expect(screen.getByRole('button', { name: /So hai bản/ })).toBeInTheDocument()
  })

  it('ticks, never opens the version, when the click lands beside the box or beside the menu button', async () => {
    renderTab()
    const row = screen.getByRole('row', { name: /BDM_X_02/ })
    const cell = (key: string) => row.querySelector(`[data-column-key="${key}"]`) as HTMLElement
    await userEvent.click(cell('pick'))
    await userEvent.click(cell('actions'))
    await userEvent.click(cell('pick').querySelector('label') as HTMLElement)
    expect(screen.getByRole('checkbox', { name: /BDM_X_02/ })).toBeChecked()
    expect(screen.getByTestId('where')).toHaveTextContent('/p?tab=bom')
  })

  it('does not offer to clear filters when the address carries ?bom=', () => {
    renderTab('/p?tab=bom&bom=2')
    expect(screen.queryByRole('button', { name: /Xóa lọc/ })).toBeNull()
  })

  it('says so when the product has no version, and only creators get the create button', async () => {
    state.items = []
    state.total = 0
    const { unmount } = renderTab()
    expect(screen.getByText('Mã này chưa có bản định mức nào.')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lập bản mới' })).toBeNull()
    unmount()
    state.perms.add('bom.create')
    renderTab()
    await userEvent.click(screen.getByRole('button', { name: 'Lập bản mới' }))
    expect(screen.getByRole('dialog')).toBeInTheDocument()
  })

  it('searches and filters on the server, then clears everything at once', async () => {
    renderTab()
    const last = () => state.calls[state.calls.length - 1].params
    fireEvent.change(screen.getByRole('textbox', { name: 'Tìm bản định mức' }), { target: { value: ' 5 ' } })
    await waitFor(() => expect(last()).toMatchObject({ product_id: 7, q: '5', page: 1 }))
    await userEvent.click(screen.getByRole('button', { name: 'Hiệu lực', pressed: false }))
    await userEvent.click(screen.getByRole('button', { name: 'Nháp' }))
    expect(last()).toMatchObject({ q: '5', status: [3, 1] })
    await userEvent.click(screen.getByRole('button', { name: /Xóa lọc/ }))
    await waitFor(() => expect(last()).not.toHaveProperty('q'))
    expect(last()).not.toHaveProperty('status')
  })

  it('filters by carton size from the more-filters box (CR-943)', async () => {
    renderTab()
    const last = () => state.calls[state.calls.length - 1].params
    await userEvent.click(screen.getByRole('button', { name: /Lọc thêm/ }))
    expect(screen.getByRole('combobox', { name: 'Có vật tư' })).toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Bộ hao hụt' })).toBeInTheDocument()
    await userEvent.type(screen.getByRole('textbox', { name: 'Quy cách thùng' }), '20')
    await waitFor(() => expect(last()).toMatchObject({ product_id: 7, carton_qty: 20, page: 1 }))
    await userEvent.click(within(screen.getByRole('group', { name: 'Loại bản' })).getByRole('button', { name: 'Bản gốc' }))
    expect(last()).toMatchObject({ carton_qty: 20, is_revision: false })
    expect(screen.getByText('2 bản khớp')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Xong' }))
    await userEvent.click(screen.getByRole('button', { name: 'Bỏ lọc Quy cách thùng: 20' }))
    expect(last()).not.toHaveProperty('carton_qty')
    expect(last()).toMatchObject({ is_revision: false })
    await userEvent.click(screen.getByRole('button', { name: /Lọc thêm/ }))
    await userEvent.click(screen.getByRole('button', { name: 'Bỏ các lọc này' }))
    expect(last()).not.toHaveProperty('is_revision')
  })

  it('tells an empty search result from a product without versions', () => {
    state.items = []
    state.total = 0
    renderTab()
    fireEvent.change(screen.getByRole('textbox', { name: 'Tìm bản định mức' }), { target: { value: 'zzz' } })
    expect(screen.getByText('Không có bản định mức nào khớp bộ lọc.')).toBeInTheDocument()
    expect(screen.queryByText('Mã này chưa có bản định mức nào.')).toBeNull()
  })

  it('does not call the list without bom.read', () => {
    state.perms = new Set()
    renderTab()
    expect(state.calls.every((c) => !c.enabled)).toBe(true)
    expect(screen.getByText('Bạn chưa được cấp quyền xem định mức.')).toBeInTheDocument()
  })
})
