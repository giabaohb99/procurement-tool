import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockReason } from '../types/stock-doc'
import { StockReasonListPage } from './stock-reason-list-page'

const apiGet = vi.fn()
const apiPatch = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: vi.fn() } }))

function reason(over: Partial<StockReason>): StockReason {
  return {
    id: 1,
    code: 'XUAT_SX',
    name: 'Xuất sản xuất',
    doc_type: 2,
    doc_type_label: 'Xuất',
    report_group: 3,
    is_loss: false,
    is_zero_cost: false,
    needs_source: false,
    is_system: true,
    is_active: true,
    sort_order: 1,
    description: '',
    from_sub_kind: 1,
    to_sub_kind: null,
    ...over,
  }
}

const ROWS = [
  reason({}),
  reason({ id: 2, code: 'DOI_LO', name: 'Đổi lô, gộp lô', doc_type: 3, doc_type_label: 'Chuyển', from_sub_kind: 2, to_sub_kind: 1 }),
  reason({ id: 3, code: 'CHUYEN_TH', name: 'Chuyển thương hiệu', doc_type: 3, doc_type_label: 'Chuyển', from_sub_kind: null }),
  reason({ id: 4, code: 'XUAT_HUY', name: 'Xuất hủy', from_sub_kind: 5, bins_locked: true }),
]

function renderPage() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <StockReasonListPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  apiPatch.mockReset()
  apiGet.mockResolvedValue({ total: ROWS.length, items: ROWS })
  granted = new Set(['warehouse.read'])
})

/** Màn danh mục Loại nhập xuất (bao-CR-810 plan 261219 mục 11, A1 duyệt 19/12). */
describe('StockReasonListPage', () => {
  it('lists the bins with the empty-bin wording and has no action column', async () => {
    renderPage()
    const row = (await screen.findByText('CHUYEN_TH')).closest('tr') as HTMLElement
    expect(within(row).getByText('Người lập chọn')).toBeInTheDocument()
    expect(within(row).getByText('Kho đến người lập chọn')).toBeInTheDocument()
    expect(within(screen.getByText('XUAT_SX').closest('tr') as HTMLElement).getByText('Ra khỏi kho')).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /Thao tác/ })).toBeNull()
  })

  it('a reader opens the full detail without any editable bin or save button', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByText('DOI_LO'))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Chờ kiểm')).toBeInTheDocument()
    expect(within(dialog).getByText('Đổi ngăn chỉ áp cho lần lưu phiếu sau; phiếu đã lưu giữ nguyên ngăn cũ.')).toBeInTheDocument()
    expect(within(dialog).queryByRole('combobox')).toBeNull()
    expect(within(dialog).queryByRole('button', { name: 'Lưu' })).toBeNull()
  })

  it('warehouse.write edits the bins once; the same bin on both sides is blocked before sending', async () => {
    const user = userEvent.setup()
    granted = new Set(['warehouse.read', 'warehouse.write'])
    apiPatch.mockResolvedValue(ROWS[1])
    renderPage()
    await user.click(await screen.findByText('DOI_LO'))
    const dialog = await screen.findByRole('dialog')
    await user.click(within(dialog).getByLabelText('Ngăn đi'))
    await user.click(screen.getByRole('option', { name: 'Dùng được' }))
    await user.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    expect(await within(dialog).findByRole('alert')).toHaveTextContent('Ngăn đi và ngăn đến không được trùng nhau')
    expect(apiPatch).not.toHaveBeenCalled()
    await user.click(within(dialog).getByLabelText('Ngăn đi'))
    await user.click(screen.getByRole('option', { name: 'Lỗi' }))
    await user.dblClick(within(dialog).getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch).toHaveBeenCalledWith('/api/stock/reasons/2', { from_sub_kind: 3, to_sub_kind: 1 })
  })

  it('a system reason shows the badge and read-only bins even for an editor', async () => {
    const user = userEvent.setup()
    granted = new Set(['warehouse.read', 'warehouse.write'])
    renderPage()
    const row = (await screen.findByText('XUAT_HUY')).closest('tr') as HTMLElement
    expect(within(row).getByText('Hệ thống')).toBeInTheDocument()
    await user.click(within(row).getByText('XUAT_HUY'))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Loại hệ thống')).toBeInTheDocument()
    expect(
      within(dialog).getByText('Loại hệ thống, không đổi ngăn ở đây; cần đổi thì báo quản trị hệ thống.'),
    ).toBeInTheDocument()
    expect(within(dialog).queryByRole('combobox')).toBeNull()
    expect(within(dialog).queryByRole('button', { name: 'Lưu' })).toBeNull()
  })

  //  Chủ dự án báo 19/12: không có ô tìm / lọc, và hai trạng thái nhìn như nhau.
  it('searches by name without diacritics and tells a filtered-empty table apart', async () => {
    const user = userEvent.setup()
    renderPage()
    await screen.findByText('CHUYEN_TH')
    await user.type(screen.getByLabelText('Tìm loại nhập xuất'), 'xuat huy')
    await waitFor(() => expect(screen.queryByText('CHUYEN_TH')).toBeNull())
    expect(screen.getByText('XUAT_HUY')).toBeInTheDocument()
    await user.clear(screen.getByLabelText('Tìm loại nhập xuất'))
    await user.type(screen.getByLabelText('Tìm loại nhập xuất'), 'khong co loai nay')
    expect(await screen.findByText('Không có loại nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('shows inactive reasons with a different badge from active ones', async () => {
    apiGet.mockResolvedValue({ total: 2, items: [ROWS[0], reason({ id: 9, code: 'NHAP_MAU', is_active: false })] })
    renderPage()
    const active = within((await screen.findByText('XUAT_SX')).closest('tr') as HTMLElement).getByText('Đang dùng')
    const inactive = within(screen.getByText('NHAP_MAU').closest('tr') as HTMLElement).getByText('Ngừng dùng')
    expect(active.className).not.toBe(inactive.className)
  })

  it('an issue reason keeps its to-bin read-only even for an editor', async () => {
    const user = userEvent.setup()
    granted = new Set(['warehouse.read', 'warehouse.write'])
    renderPage()
    await user.click(await screen.findByText('XUAT_SX'))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getAllByRole('combobox')).toHaveLength(1)
    expect(within(dialog).getByText('Ra khỏi kho')).toBeInTheDocument()
  })
})
