import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { Toaster, toast } from 'sonner'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail } from '../types/bom'
import { MaterialNeedPanel } from './material-need-panel'

const state = vi.hoisted(() => ({
  perms: new Set<string>(), status: 1, sets: [] as unknown[], carton: 12, box: 0,
  list: vi.fn(), scope: vi.fn(), calculate: vi.fn(), items: vi.fn(), addItem: vi.fn(), updateItem: vi.fn(), removeItem: vi.fn(), copyItems: vi.fn(), addFromSet: vi.fn(), removeItems: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/bom-api', () => ({ bomApi: { list: state.list } }))
vi.mock('../api/bom-waste-api', () => ({
  bomWasteApi: { calculate: state.calculate, items: state.items, addItem: state.addItem, updateItem: state.updateItem, removeItem: state.removeItem, copyItems: state.copyItems, addFromSet: state.addFromSet, removeItems: state.removeItems },
}))
vi.mock('../api/waste-set-api', () => ({ wasteSetApi: { list: () => Promise.resolve(state.sets) } }))

const line = { parent_product_code: 'HH', component_name: '', component_text: '', line_roles: [1], effective_supplied_by: 1, net_qty: 545, loss_pct: 2, waste_qty: 11, qty: 556, unit_name: 'Cái', level: 1 }
const result = {
  qty: 500, unit_name: 'Chai', warnings: [],
  extra_qty: 45, make_qty: 545,
  lines: [
    { ...line, component_id: 11, component_code: 'CHAI-1' },
    { ...line, component_id: 12, component_code: 'NHAN-1', line_roles: [3], loss_pct: 0, waste_qty: 0, qty: 545, effective_supplied_by: 3 },
    { ...line, level: 2, parent_product_code: 'RUOT', component_id: 13, component_code: 'NL-1', line_roles: [9] },
  ],
}
const broken = { id: 1, waste_set_id: 8, name: 'Bể khi chiết', qty: '20.000', basis: 1 }
const torn = { id: 2, waste_set_id: null, name: 'Thùng rách', qty: '7.500', basis: 1 }
const savedSets = [
  { id: 8, name: 'Đóng chai', is_favorite: true, note: '', item_names: ['Bể khi chiết', 'Rách nhãn'], bom_count: 1 },
  { id: 9, name: 'Gia công', is_favorite: false, note: '', item_names: [], bom_count: 0 },
]
const label = { id: 30, waste_set_id: 8, name: 'Rách nhãn', qty: '50.000', basis: 1 }

beforeEach(() => {
  vi.clearAllMocks()
  //  Thông báo sống ngoài component, còn sót từ bài trước thì hiện lại ở bài sau.
  toast.dismiss()
  state.perms = new Set(['bom.read', 'bom.write'])
  state.status = 1
  state.sets = savedSets
  state.carton = 12
  state.box = 0
  state.list.mockResolvedValue({ total: 0, items: [] })
  state.calculate.mockResolvedValue(result)
  state.items.mockResolvedValue([broken, torn])
  state.addItem.mockImplementation((_bom: number, body: object) => Promise.resolve({ id: 77, waste_set_id: null, ...body }))
  state.updateItem.mockImplementation((_bom: number, id: number, body: object) => Promise.resolve({ ...(id === 1 ? broken : torn), ...body }))
  state.removeItem.mockResolvedValue(null)
  state.removeItems.mockResolvedValue(null)
})

const open = () => {
  const bom = { id: 5, code: 'BDM_HH_05', status: state.status, base_unit_name: 'Chai', carton_qty: state.carton, box_qty: state.box } as BomDetail
  return render(<MemoryRouter><QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MaterialNeedPanel bom={bom} onScopeChange={state.scope} /><Toaster /></QueryClientProvider></MemoryRouter>)
}
const opened = async () => {
  open()
  await screen.findByRole('region', { name: 'Vật tư' })
}
const expand = (label: string) => userEvent.click(screen.getByRole('button', { name: new RegExp(`^${label}`) }))
const retype = async (name: string, text: string) => {
  const box = screen.getByLabelText(name)
  await userEvent.clear(box)
  await userEvent.type(box, `${text}{Enter}`)
}

describe('MaterialNeedPanel', () => {
  it('calculates 500 on open and shows one row per kind with the quantity to issue', async () => {
    await opened()
    expect(screen.getByLabelText('Số lượng sản xuất')).toHaveValue('500')
    expect(state.calculate.mock.calls).toEqual([[5, 500]])
    const table = within(screen.getByRole('region', { name: 'Vật tư' }))
    expect(table.getAllByRole('columnheader').map((h) => h.textContent)).toEqual(['Loại hàng', 'Phải cấp'])
    expect(table.getAllByRole('row').slice(1).map((r) => r.textContent)).toEqual(['Bao bì chứa556 Cái', 'Nhãn545 Cái'])
  })

  it('opens a kind to show its materials with the loss, and closes it again', async () => {
    await opened()
    expect(screen.queryByText('CHAI-1')).not.toBeInTheDocument()
    await expand('Bao bì chứa')
    expect(screen.getByText('CHAI-1').closest('li')).toHaveTextContent('CHAI-1556 Cáihao 11')
    await expand('Bao bì chứa')
    expect(screen.queryByText('CHAI-1')).not.toBeInTheDocument()
  })

  it('names who supplies a material and hides the loss when there is none', async () => {
    await opened()
    await expand('Nhãn')
    const item = screen.getByText(/Nơi gia công lo/).closest('li')
    expect(item).toHaveTextContent('545 Cái')
    expect(item).not.toHaveTextContent(/hao/)
  })

  it('shows no money anywhere', async () => {
    await opened()
    expect(document.body).not.toHaveTextContent(/[Tt]iền|[Cc]hi phí|[Gg]iá |\d ?đ/)
  })

  it('exports the typed quantity, with inner materials once they are opened', async () => {
    await opened()
    await retype('Số lượng sản xuất', '750')
    await waitFor(() => expect(state.calculate).toHaveBeenLastCalledWith(5, 750))
    expect(state.scope).toHaveBeenLastCalledWith({ levels: '1', qty: 750 })
    expect(screen.queryByText('NL-1')).not.toBeInTheDocument()
    await userEvent.click(screen.getByRole('checkbox', { name: 'Mở nguyên liệu trong ruột' }))
    await expand('Trong RUOT')
    expect(screen.getByText('NL-1')).toBeInTheDocument()
    expect(state.scope).toHaveBeenLastCalledWith({ levels: 'all', qty: 750 })
    expect(state.calculate).toHaveBeenCalledTimes(2)
  })

  it('recalculates on a quick quantity, and goes back to 500 when the box is left empty', async () => {
    await opened()
    await userEvent.click(screen.getByRole('button', { name: '1.000' }))
    await waitFor(() => expect(state.calculate).toHaveBeenLastCalledWith(5, 1000))
    const box = screen.getByLabelText('Số lượng sản xuất')
    await userEvent.clear(box)
    expect(state.scope).toHaveBeenLastCalledWith(null)
    expect(screen.getByRole('cell', { name: '556 Cái' })).toBeInTheDocument()
    await userEvent.tab()
    expect(box).toHaveValue('500')
  })

  it('says how many more to make under the items, and nothing when there is no item', async () => {
    await opened()
    expect(screen.getByText('Làm thêm 45 Chai, tính vật tư cho 545 Chai')).toBeInTheDocument()
    state.removeItem.mockResolvedValue(null)
    for (const name of ['Bể khi chiết', 'Thùng rách']) {
      await userEvent.click(screen.getByRole('button', { name: `Thao tác khoản ${name}` }))
      await userEvent.click(await screen.findByRole('menuitem', { name: 'Xóa' }))
      await waitFor(() => expect(screen.queryByLabelText(`Số lượng ${name}`)).not.toBeInTheDocument())
    }
    expect(screen.queryByText(/Làm thêm/)).not.toBeInTheDocument()
  })

  it('saves only the field that changed when leaving it, and nothing when it did not change', async () => {
    await opened()
    await userEvent.click(screen.getByLabelText('Số lượng Bể khi chiết'))
    await userEvent.tab()
    expect(state.updateItem).not.toHaveBeenCalled()
    await retype('Số lượng Bể khi chiết', '1500')
    await waitFor(() => expect(state.updateItem).toHaveBeenLastCalledWith(5, 1, { qty: 1500 }))
    await waitFor(() => expect(state.calculate).toHaveBeenCalledTimes(2))
    await retype('Tên khoản Thùng rách', 'Thùng móp')
    await waitFor(() => expect(state.updateItem).toHaveBeenLastCalledWith(5, 2, { name: 'Thùng móp' }))
    expect(await screen.findByLabelText('Số lượng Thùng móp')).toHaveValue('7,5')
  })

  it('goes back to the saved quantity when the server refuses', async () => {
    state.updateItem.mockRejectedValueOnce(new Error('mạng'))
    await opened()
    await retype('Số lượng Bể khi chiết', '10')
    await waitFor(() => expect(screen.getByLabelText('Số lượng Bể khi chiết')).toHaveValue('20'))
  })

  it('removes a row at once and Hoàn tác adds the same row back with its set', async () => {
    await opened()
    await userEvent.click(screen.getByRole('button', { name: 'Thao tác khoản Bể khi chiết' }))
    await userEvent.click(await screen.findByRole('menuitem', { name: 'Xóa' }))
    await waitFor(() => expect(screen.queryByLabelText('Số lượng Bể khi chiết')).not.toBeInTheDocument())
    expect(state.removeItem).toHaveBeenCalledWith(5, 1)
    await userEvent.click(await screen.findByRole('button', { name: 'Hoàn tác' }))
    expect(state.addItem).toHaveBeenCalledWith(5, { name: 'Bể khi chiết', qty: 20, basis: 1, waste_set_id: 8 })
    expect(await screen.findByLabelText('Số lượng Bể khi chiết')).toHaveValue('20')
  })

  it('adds a typed item once per run, linked to no set, and opens the next empty row', async () => {
    await opened()
    await userEvent.click(screen.getByRole('button', { name: 'Thêm khoản' }))
    await waitFor(() => expect(screen.getByLabelText('Tên khoản mới')).toHaveFocus())
    await userEvent.type(screen.getByLabelText('Tên khoản mới'), 'Thử máy')
    await userEvent.type(screen.getByLabelText('Số lượng khoản mới'), '3000')
    expect(screen.getByLabelText('Số lượng khoản mới')).toHaveValue('3.000')
    await userEvent.keyboard('{Enter}')
    await waitFor(() => expect(state.addItem).toHaveBeenLastCalledWith(5, { name: 'Thử máy', qty: 3000, basis: 1 }))
    await waitFor(() => expect(screen.getByLabelText('Tên khoản mới')).toHaveValue(''))
    expect(screen.getByLabelText('Số lượng khoản mới')).toHaveValue('')
    await userEvent.keyboard('{Enter}')
    expect(state.addItem).toHaveBeenCalledTimes(1)
  })

  it('picks a set after previewing its items, reports the skipped names, and Hoàn tác removes only what was added', async () => {
    state.addFromSet.mockResolvedValue({ added: [label], skipped: ['Bể khi chiết'] })
    await opened()
    await userEvent.click(screen.getByRole('combobox', { name: 'Chọn bộ hao hụt' }))
    const favorite = await screen.findByText('Đóng chai')
    expect(screen.getByText('Bể khi chiết, Rách nhãn')).toBeInTheDocument()
    expect(favorite.compareDocumentPosition(screen.getByText('Gia công')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    await userEvent.click(favorite)
    await waitFor(() => expect(state.addFromSet).toHaveBeenCalledWith(5, 8))
    expect(await screen.findByLabelText('Số lượng Rách nhãn')).toHaveValue('50')
    const notice = (await screen.findByText('Đã thêm 1 khoản từ bộ Đóng chai')).closest('li') as HTMLElement
    expect(within(notice).getByText('Bỏ qua khoản đã có: Bể khi chiết')).toBeInTheDocument()
    await userEvent.click(within(notice).getByRole('button', { name: 'Hoàn tác' }))
    expect(state.removeItems).toHaveBeenCalledWith(5, [30])
    await waitFor(() => expect(screen.queryByLabelText('Số lượng Rách nhãn')).not.toBeInTheDocument())
    expect(screen.getByLabelText('Số lượng Bể khi chiết')).toBeInTheDocument()
  })

  it('offers only the packs this version declares, and saves a basis change alone', async () => {
    await opened()
    await userEvent.click(screen.getByRole('combobox', { name: 'Cách tính Bể khi chiết' }))
    expect(screen.getAllByRole('option').map((o) => o.textContent)).toEqual(['Cố định mỗi đợt', '% số lượng sản xuất', 'Mỗi Chai', 'Mỗi thùng12 Chai'])
    await userEvent.click(screen.getByRole('option', { name: /thùng/ }))
    await waitFor(() => expect(state.updateItem).toHaveBeenLastCalledWith(5, 1, { basis: 3 }))
  })

  it('shows a percent sign and caps the percent at 100', async () => {
    state.items.mockResolvedValue([{ ...broken, qty: '2.000', basis: 5 }, torn])
    await opened()
    expect(screen.getByLabelText('Số lượng Bể khi chiết').closest('td')).toHaveTextContent('%')
    expect(screen.getByLabelText('Số lượng Thùng rách').closest('td')).toHaveTextContent('Chai')
    await retype('Số lượng Bể khi chiết', '500')
    await waitFor(() => expect(state.updateItem).toHaveBeenLastCalledWith(5, 1, { qty: 100 }))
  })

  it('keeps a basis whose pack is gone and says it is not counted', async () => {
    state.carton = 0
    state.items.mockResolvedValue([{ ...broken, basis: 3 }])
    await opened()
    expect(screen.getByRole('combobox', { name: 'Cách tính Bể khi chiết' })).toHaveTextContent('Mỗi thùngchưa khai quy cách')
    expect(screen.getByText('Chưa khai quy cách nên chưa tính')).toBeInTheDocument()
  })

  it('opens the waste sets in a new tab so typed text is not lost', async () => {
    await opened()
    const link = screen.getByRole('link', { name: 'Bộ hao hụt' })
    expect(link).toHaveAttribute('href', '/production/waste-sets')
    expect(link).toHaveAttribute('target', '_blank')
  })

  it('lets the editor add loss items to an active version', async () => {
    state.status = 3
    await opened()
    expect(screen.getByRole('button', { name: 'Thêm khoản' })).toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Chọn bộ hao hụt' })).toBeInTheDocument()
  })

  it.each([['a reader', ['bom.read'], 1], ['a pending version', ['bom.read', 'bom.write'], 2], ['a reader of an active version', ['bom.read'], 3], ['a retired version', ['bom.read', 'bom.write'], 4]])('has no edit field for %s', async (_name, perms, status) => {
    state.perms = new Set(perms)
    state.status = status
    await opened()
    expect(screen.getAllByRole('textbox')).toHaveLength(1)
    expect(screen.queryByRole('link', { name: 'Bộ hao hụt' })).not.toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Chọn bộ hao hụt' })).not.toBeInTheDocument()
    expect(screen.getByText('Bể khi chiết').closest('tr')).toHaveTextContent('20 ChaiCố định mỗi đợt')
  })
})
