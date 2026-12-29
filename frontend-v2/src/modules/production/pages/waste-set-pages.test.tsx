import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { Toaster } from 'sonner'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'
import { WasteSetDetailPage } from './waste-set-detail-page'
import { WasteSetListPage } from './waste-set-list-page'

const state = vi.hoisted(() => ({ perms: new Set<string>() }))
const api = vi.hoisted(() => ({
  list: vi.fn(), get: vi.fn(), create: vi.fn(), update: vi.fn(), remove: vi.fn(), duplicate: vi.fn(), addItem: vi.fn(), updateItem: vi.fn(), removeItem: vi.fn(),
}))
const listBoms = vi.hoisted(() => vi.fn())
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/waste-set-api', () => ({ wasteSetApi: api }))
vi.mock('../api/bom-api', () => ({ bomApi: { list: listBoms } }))

const bottling = { id: 8, name: 'Đóng chai', is_favorite: true, note: '' }
const assembly = { id: 9, name: 'Gia công', is_favorite: false, note: '' }
const broken = { id: 1, line_no: 1, name: 'Bể khi chiết', qty: '1200.000', basis: 2 }
const torn = { id: 2, line_no: 2, name: 'Thùng rách', qty: '7.500', basis: 1 }
const bom = {
  id: 5, code: 'BDM_HH_05', product_id: 1, product_code: 'HH', product_name: 'Chai lau sàn', version_no: 2, status: 3, is_default: true,
  processor_name: '', valid_from: '2026-01-01', valid_to: null, line_count: 1, unnamed_line_count: 0,
}

beforeEach(() => {
  vi.clearAllMocks()
  localStorage.clear()
  state.perms = new Set(['bom.read', 'bom.write'])
  api.list.mockResolvedValue([
    { ...bottling, item_names: ['Bể khi chiết', 'Thùng rách'], bom_count: 1 },
    { ...assembly, item_names: [], bom_count: 0 },
  ])
  api.get.mockImplementation((id: number) => Promise.resolve({ ...(id === 8 ? bottling : { ...assembly, id }), items: id === 8 ? [broken, torn] : [] }))
  api.addItem.mockImplementation((_set: number, body: object) => Promise.resolve({ id: 77, line_no: 3, ...body }))
  api.updateItem.mockImplementation((_set: number, id: number, body: object) => Promise.resolve({ ...(id === 1 ? broken : torn), ...body }))
  api.removeItem.mockResolvedValue(null)
  api.remove.mockResolvedValue(null)
  listBoms.mockResolvedValue({ total: 1, items: [bom] })
})

function ShowPath() {
  const { pathname, search } = useLocation()
  return <output aria-label="Đường dẫn">{pathname + search}</output>
}
const open = (path = '/production/waste-sets') =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
        <Routes>
          <Route path="/production/waste-sets" element={<WasteSetListPage />} />
          <Route path="/production/waste-sets/:id" element={<WasteSetDetailPage />} />
          <Route path="*" element={null} />
        </Routes>
        <ShowPath />
        <ConfirmDialogHost />
        <Toaster />
      </QueryClientProvider>
    </MemoryRouter>,
  )
const path = () => screen.getByLabelText('Đường dẫn').textContent
const pickMenu = async (trigger: string, item: string) => {
  await userEvent.click(await screen.findByRole('button', { name: trigger }))
  await userEvent.click(await screen.findByRole('menuitem', { name: item }))
}

describe('WasteSetListPage', () => {
  it('opens a set by clicking its row, and its BOM list by clicking the count', async () => {
    const view = open()
    const row = (await screen.findByText('Đóng chai')).closest('tr') as HTMLElement
    expect(within(row).getByText('Bể khi chiết, Thùng rách')).toBeInTheDocument()
    expect(within(row).queryByRole('textbox')).not.toBeInTheDocument()
    await userEvent.click(screen.getByRole('link', { name: '1 định mức đang dùng Đóng chai' }))
    expect(path()).toBe('/production/waste-sets/8?tab=boms')
    view.unmount()
    open()
    await userEvent.click(await screen.findByText('Gia công'))
    expect(path()).toBe('/production/waste-sets/9')
  })

  it('asks for a name and goes straight into the new set', async () => {
    api.create.mockResolvedValue({ ...assembly, id: 12, name: 'Phối trộn', items: [] })
    open()
    await userEvent.click(await screen.findByRole('button', { name: 'Thêm bộ' }))
    const dialog = within(await screen.findByRole('dialog'))
    expect(dialog.getByRole('button', { name: 'Thêm bộ' })).toBeDisabled()
    await userEvent.type(dialog.getByLabelText('Tên bộ'), ' Phối trộn {Enter}')
    await waitFor(() => expect(path()).toBe('/production/waste-sets/12'))
    expect(api.create.mock.calls[0][0]).toEqual({ name: 'Phối trộn', note: '' })
  })

  it('stars, duplicates and deletes without opening the row', async () => {
    api.update.mockResolvedValue({ ...assembly, is_favorite: true, items: [] })
    api.duplicate.mockResolvedValue({ ...bottling, id: 13, name: 'Đóng chai (bản sao)', items: [] })
    open()
    await userEvent.click(await screen.findByRole('button', { name: 'Hay dùng Gia công' }))
    expect(api.update.mock.calls[0]).toEqual([9, { is_favorite: true }])
    await pickMenu('Thao tác bộ Đóng chai', 'Nhân bản')
    await waitFor(() => expect(api.duplicate.mock.calls[0][0]).toBe(8))
    await pickMenu('Thao tác bộ Đóng chai', 'Xóa')
    expect(api.remove).not.toHaveBeenCalled()
    await userEvent.click(within(await screen.findByRole('alertdialog')).getByRole('button', { name: 'Xóa' }))
    await waitFor(() => expect(api.remove.mock.calls[0][0]).toBe(8))
    expect(path()).toBe('/production/waste-sets')
  })

  it('hides every edit control without bom.write', async () => {
    state.perms = new Set(['bom.read'])
    open()
    await screen.findByText('Đóng chai')
    expect(screen.queryByRole('button', { name: /^(Thêm bộ|Thao tác bộ|Hay dùng)/ })).not.toBeInTheDocument()
  })

  it('says it is empty and offers the add button; without permission it calls nothing', async () => {
    api.list.mockResolvedValue([])
    const view = open()
    expect(await screen.findByText('Chưa có bộ hao hụt nào.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Thêm bộ' })).toBeInTheDocument()
    view.unmount()
    vi.clearAllMocks()
    state.perms = new Set()
    open()
    expect(screen.getByText('Bạn chưa được cấp quyền xem bộ hao hụt.')).toBeInTheDocument()
    expect(api.list).not.toHaveBeenCalled()
  })
})

describe('WasteSetDetailPage', () => {
  it('edits in place, sends only the changed field, and duplicates with a free name', async () => {
    open('/production/waste-sets/8')
    const box = await screen.findByLabelText('Số lượng Bể khi chiết')
    await userEvent.clear(box)
    await userEvent.type(box, '1500{Enter}')
    await waitFor(() => expect(api.updateItem).toHaveBeenLastCalledWith(8, 1, { qty: 1500 }))
    await pickMenu('Thao tác khoản Thùng rách', 'Nhân bản')
    await waitFor(() => expect(api.addItem).toHaveBeenLastCalledWith(8, { name: 'Thùng rách (bản sao)', qty: 7.5, basis: 1 }))
  })

  it('puts a deleted expense back at its old position', async () => {
    api.addItem.mockResolvedValue({ ...broken, id: 78 })
    open('/production/waste-sets/8')
    await pickMenu('Thao tác khoản Bể khi chiết', 'Xóa')
    await waitFor(() => expect(screen.queryByLabelText('Số lượng Bể khi chiết')).not.toBeInTheDocument())
    await userEvent.click(await screen.findByRole('button', { name: 'Hoàn tác' }))
    await waitFor(() => expect(api.addItem).toHaveBeenLastCalledWith(8, { name: 'Bể khi chiết', qty: 1200, basis: 2, line_no: 1 }))
    await screen.findByLabelText('Số lượng Bể khi chiết')
    expect(screen.getAllByLabelText(/^Tên khoản /).map((el) => (el as HTMLInputElement).value)).toEqual(['Bể khi chiết', 'Thùng rách'])
  })

  it('searches without accents and clears the search when adding, keeping a rejected row open', async () => {
    api.addItem.mockRejectedValue(new Error('Bộ này đã có khoản Thùng rách'))
    open('/production/waste-sets/8')
    await screen.findByLabelText('Tên khoản Bể khi chiết')
    await userEvent.type(screen.getByPlaceholderText('Tìm khoản'), 'thung')
    await waitFor(() => expect(screen.queryByLabelText('Tên khoản Bể khi chiết')).not.toBeInTheDocument())
    await userEvent.click(screen.getByRole('button', { name: 'Thêm khoản' }))
    expect(screen.getByLabelText('Tên khoản Bể khi chiết')).toBeInTheDocument()
    await userEvent.type(screen.getByLabelText('Tên khoản mới'), 'Thùng rách{Enter}')
    await waitFor(() => expect(api.addItem).toHaveBeenCalled())
    expect(screen.getByLabelText('Tên khoản mới')).toHaveValue('Thùng rách')
  })

  it('lists the BOMs using the set in the second tab', async () => {
    open('/production/waste-sets/8')
    await userEvent.click(await screen.findByRole('tab', { name: 'Định mức đang dùng (1)' }))
    expect(path()).toBe('/production/waste-sets/8?tab=boms')
    expect(await screen.findByText('Chai lau sàn')).toBeInTheDocument()
    expect(listBoms.mock.calls.every(([params]) => params.waste_set_id === 8)).toBe(true)
  })

  it('shows plain text without bom.write', async () => {
    state.perms = new Set(['bom.read'])
    open('/production/waste-sets/8')
    const row = (await screen.findByText('Bể khi chiết')).closest('tr') as HTMLElement
    expect(row).toHaveTextContent('1.200 Mỗi đơn vị thành phẩm')
    expect(screen.queryByRole('button', { name: /^Thao tác|Thêm khoản/ })).not.toBeInTheDocument()
  })
})
