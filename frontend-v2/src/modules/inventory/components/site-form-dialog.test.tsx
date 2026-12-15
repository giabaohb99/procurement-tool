import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'
import type { WarehouseSite } from '../types/warehouse-site'
import { DEGO_CT, makeSub } from '../utils/warehouse-site-fixture'
import { SiteFormDialog } from './site-form-dialog'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPatch = vi.fn()
const apiDelete = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: (...args: unknown[]) => apiDelete(...args),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))

function renderDialog(site: WarehouseSite | null, onSaved = vi.fn()) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <SiteFormDialog open site={site} onOpenChange={vi.fn()} onSaved={onSaved} />
      <ConfirmDialogHost />
    </QueryClientProvider>,
  )
  //  Bài chạy chậm khi cả thư mục chạy cùng lúc (quá 5 giây): ô chữ đặt giá trị một lần bằng `setText`, không gõ từng phím;
  //  `user` chỉ còn cho ô chọn Radix và nút, không chờ giữa hai thao tác.
  return { user: userEvent.setup({ delay: null }), onSaved }
}

/** Đặt cả chuỗi vào ô chữ một lần (một lần vẽ lại), thay cho gõ từng phím. */
function setText(element: HTMLElement, value: string) {
  fireEvent.change(element, { target: { value } })
}

function textbox(name: string) {
  return screen.getByRole('textbox', { name })
}

beforeEach(() => {
  apiGet.mockReset().mockResolvedValue({ items: [], total: 0 })
  apiPost.mockReset()
  apiPatch.mockReset()
  apiDelete.mockReset()
  granted = new Set(['warehouse.write', 'warehouse.create', 'warehouse.delete'])
})

describe('SiteFormDialog (screen 4)', () => {
  it('has no technical flag on the form: no parent, no group, no ledger, no defect switch', () => {
    renderDialog(DEGO_CT)
    for (const banned of [/Thuộc kho tổng/, /Là kho tổng/, /Dùng sổ kho/, /Là kho lỗi/, /Kho cha/]) {
      expect(screen.queryByText(banned)).toBeNull()
      expect(screen.queryByLabelText(banned)).toBeNull()
    }
  })

  it('creates a site with the SiteCreate body and the edited sub table: code upper case, no active flag', async () => {
    const saved = { ...DEGO_CT, id: 77, code: 'KHOMOI', name: 'Kho mới' }
    apiPost.mockResolvedValue(saved)
    const { user, onSaved } = renderDialog(null)
    setText(screen.getByLabelText('Mã kho'), 'khomoi')
    setText(screen.getByLabelText('Tên kho'), ' Kho mới ')
    //  Sửa bảng mẫu trước khi lưu: đổi tên dòng 2, xóa dòng 3 (Bán thành phẩm), gõ mã dòng 1.
    setText(textbox('Tên cột dòng 2'), 'Bao bì nhựa')
    await user.click(screen.getByRole('button', { name: 'Xóa kho con dòng 3' }))
    setText(textbox('Mã kho con dòng 1'), 'khomoinl')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    const [url, body] = apiPost.mock.calls[0]
    expect(url).toBe('/api/stock/sites')
    expect(body).toMatchObject({ code: 'KHOMOI', name: 'Kho mới', warehouse_type: 1, supplier_id: null })
    expect(body).not.toHaveProperty('is_active')
    expect(body.subs).toEqual([
      { code: 'KHOMOINL', name: 'Nguyên liệu', sub_kind: 1, sort_order: 1, item_group_ids: [] },
      { code: '', name: 'Bao bì nhựa', sub_kind: 1, sort_order: 2, item_group_ids: [] },
      { code: '', name: 'Thành phẩm', sub_kind: 1, sort_order: 3, item_group_ids: [] },
      { code: '', name: 'Chờ kiểm', sub_kind: 2, sort_order: 4, item_group_ids: [] },
      { code: '', name: 'Lỗi', sub_kind: 3, sort_order: 5, item_group_ids: [] },
      { code: '', name: 'Hủy', sub_kind: 5, sort_order: 6, item_group_ids: [] },
    ])
    //  Kho con mới không có mã kế toán, mã liên kết (SiteSubIn không nhận).
    expect(body.subs[0]).not.toHaveProperty('misa_code')
    expect(onSaved).toHaveBeenCalledWith(saved)
  })

  it('refills the sub table from the template when the site type changes', async () => {
    const { user } = renderDialog(null)
    expect(screen.getByRole('textbox', { name: 'Tên cột dòng 7' })).toHaveValue('Hủy')
    await user.click(screen.getByRole('combobox', { name: 'Loại địa điểm' }))
    await user.click(await screen.findByRole('option', { name: 'Thương mại' }))
    //  Bảng còn đúng mẫu: điền lại luôn, không hỏi.
    expect(screen.queryByRole('alertdialog')).toBeNull()
    const names = screen.getAllByRole('textbox', { name: /^Tên cột dòng/ }).map((box) => (box as HTMLInputElement).value)
    expect(names).toEqual(['Thành phẩm', 'Hàng khách trả lỗi', 'Hủy'])
  })

  //  G4 của lượt rà phần B: trước đây đổi loại là xóa sạch chỗ đã sửa, không hỏi.
  it('asks before refilling an edited sub table and keeps both the type and the edits on No', async () => {
    const { user } = renderDialog(null)
    setText(textbox('Tên cột dòng 2'), 'Bao bì nhựa')
    await user.click(screen.getByRole('combobox', { name: 'Loại địa điểm' }))
    await user.click(await screen.findByRole('option', { name: 'Thương mại' }))
    const question = await screen.findByRole('alertdialog')
    //  Câu hỏi nêu đúng tên loại mới (lần đầu truyền số vào labelOf nên tên loại ra rỗng).
    expect(question).toHaveTextContent('Điền lại theo mẫu Thương mại sẽ bỏ hết chỗ đã sửa.')
    //  Mặc định Không: con trỏ đứng ở nút Không, nhấn Enter là giữ nguyên.
    expect(screen.getByRole('button', { name: 'Không' })).toHaveFocus()
    await user.click(screen.getByRole('button', { name: 'Không' }))
    await waitFor(() => expect(question).not.toBeInTheDocument())
    expect(textbox('Tên cột dòng 2')).toHaveValue('Bao bì nhựa')
    expect(screen.getAllByRole('textbox', { name: /^Tên cột dòng/ })).toHaveLength(7)
    expect(screen.getByRole('combobox', { name: 'Loại địa điểm' })).not.toHaveTextContent('Thương mại')
  })

  it('refills an edited sub table from the new template on Điền lại', async () => {
    const { user } = renderDialog(null)
    setText(textbox('Tên cột dòng 2'), 'Bao bì nhựa')
    await user.click(screen.getByRole('combobox', { name: 'Loại địa điểm' }))
    await user.click(await screen.findByRole('option', { name: 'Thương mại' }))
    await user.click(await screen.findByRole('button', { name: 'Điền lại' }))
    await waitFor(() => expect(screen.getAllByRole('textbox', { name: /^Tên cột dòng/ })).toHaveLength(3))
    expect(screen.getByRole('combobox', { name: 'Loại địa điểm' })).toHaveTextContent('Thương mại')
  })

  it('refuses a new site with every sub row removed instead of letting the server fall back to the template', async () => {
    const { user } = renderDialog(null)
    setText(screen.getByLabelText('Mã kho'), 'KHOMOI')
    setText(screen.getByLabelText('Tên kho'), 'Kho mới')
    for (let row = 7; row >= 1; row -= 1) fireEvent.click(screen.getByRole('button', { name: `Xóa kho con dòng ${row}` }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Kho phải có ít nhất một kho con.')).toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('has no delete-site button, only the active switch when editing (D7)', () => {
    renderDialog(DEGO_CT)
    expect(screen.queryByRole('button', { name: /Xóa kho$/ })).toBeNull()
    expect(screen.getByRole('switch', { name: 'Đang dùng' })).toBeInTheDocument()
  })

  it('lets an old site with no sub yet save its information', async () => {
    apiPatch.mockResolvedValue({ ...DEGO_CT, subs: [] })
    const { user } = renderDialog({ ...DEGO_CT, subs: [] })
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
  })

  it('refuses to save a new site without code and name, without calling the server', async () => {
    const { user } = renderDialog(null)
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Chưa có mã kho.')).toBeInTheDocument()
    expect(screen.getByText('Chưa có tên kho.')).toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('edits with the SiteUpdate body: no code, no type, then sends the sub warehouse changes', async () => {
    apiPatch.mockImplementation((url: string) =>
      Promise.resolve(url.startsWith('/api/stock/sites/') ? DEGO_CT : DEGO_CT.subs[0]),
    )
    const { user } = renderDialog(DEGO_CT)
    //  Mã và loại địa điểm khóa sau khi tạo: không có ô nhập.
    expect(screen.queryByRole('textbox', { name: 'Mã kho' })).toBeNull()
    setText(screen.getByLabelText('Tên kho'), 'Dego Cần Thơ 2')
    //  Nút Ngừng dùng của dòng đầu (NLDEGO, id 11).
    await user.click(screen.getAllByRole('button', { name: 'Ngừng dùng' })[0])
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(2))
    const [siteUrl, siteBody] = apiPatch.mock.calls[0]
    expect(siteUrl).toBe('/api/stock/sites/10')
    expect(siteBody).toMatchObject({ name: 'Dego Cần Thơ 2', is_active: true })
    expect(siteBody).not.toHaveProperty('code')
    expect(siteBody).not.toHaveProperty('warehouse_type')
    expect(apiPatch.mock.calls[1]).toEqual(['/api/stock/subs/11', { is_active: false }])
  })

  it('blocks a bad email before sending', async () => {
    const { user } = renderDialog(DEGO_CT)
    setText(screen.getByLabelText('Email'), 'kho-at-dego')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText(/Email chưa đúng dạng/)).toBeInTheDocument()
    expect(apiPatch).not.toHaveBeenCalled()
  })

  it('saves once on a double click', async () => {
    let release: (value: WarehouseSite) => void = () => {}
    apiPatch.mockImplementation(() => new Promise<WarehouseSite>((resolve) => (release = resolve)))
    const { user } = renderDialog(DEGO_CT)
    const save = screen.getByRole('button', { name: 'Lưu' })
    await user.dblClick(save)
    release(DEGO_CT)
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
  })
  //  C2 (rà phần B): lưu dừng giữa chừng (việc thứ ba trả 409), bấm Lưu lần nữa thì bản cũ gửi lại việc xóa đã xong (máy chủ
  //  trả 404) và tạo lại kho con đã tạo (trùng kho con). Mỗi việc xong phải ghi ngay vào bảng trong hộp.
  it('after a save stopped half way, saving again neither recreates the new sub nor resends the delete', async () => {
    const madeL2 = makeSub({ id: 90, code: 'DEGOCTL2', name: 'Lỗi 2', sub_kind: 1, sort_order: 6 })
    const madeQ2 = makeSub({ id: 91, code: 'DEGOCTQ2', name: 'Chờ kiểm 2', sub_kind: 1, sort_order: 7 })
    apiPatch.mockResolvedValue(DEGO_CT)
    apiDelete.mockResolvedValue(null)
    apiPost
      .mockResolvedValueOnce(madeL2)
      .mockRejectedValueOnce({ response: { status: 409, data: { error: { code: 'conflict', message: 'Mã kho con đã có' } } } })
      .mockResolvedValueOnce(madeQ2)
    const { user } = renderDialog(DEGO_CT)
    //  Dòng 3 là TPDEGO (id 13, chưa có phiếu): xóa được.
    await user.click(screen.getByRole('button', { name: 'Xóa kho con dòng 3' }))
    await user.click(screen.getByRole('button', { name: 'Thêm kho con' }))
    await user.click(screen.getByRole('button', { name: 'Thêm kho con' }))
    setText(textbox('Tên cột dòng 6'), 'Lỗi 2')
    setText(textbox('Mã kho con dòng 6'), 'DEGOCTL2')
    setText(textbox('Tên cột dòng 7'), 'Chờ kiểm 2')
    setText(textbox('Mã kho con dòng 7'), 'DEGOCTQ2')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    //  N7: lỗi nêu đúng kho con hỏng, ngay trong hộp.
    expect(await screen.findByRole('alert')).toHaveTextContent('Kho con Chờ kiểm 2: lỗi')
    expect(apiDelete).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledTimes(2)
    //  Xóa dòng 3 làm thứ tự các dòng sau đổi: các lần sửa thứ tự đó đã xong ở lượt đầu.
    const subPatches = () => apiPatch.mock.calls.filter(([url]) => String(url).startsWith('/api/stock/subs/')).length
    const patchedFirst = subPatches()

    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(3))
    expect(apiDelete).toHaveBeenCalledTimes(1)
    const createdCodes = apiPost.mock.calls.map(([, body]) => (body as { code: string }).code)
    expect(createdCodes).toEqual(['DEGOCTL2', 'DEGOCTQ2', 'DEGOCTQ2'])
    //  Không gửi lại việc sửa nào đã xong, cũng không gửi sửa kho con vừa tạo (thứ tự, tên y như máy chủ trả).
    expect(subPatches()).toBe(patchedFirst)
  })

  it('keeps the rows the server already saved when the first save fails on the site itself', async () => {
    apiPatch.mockRejectedValueOnce(new Error('mạng')).mockResolvedValue(DEGO_CT)
    apiDelete.mockResolvedValue(null)
    const { user } = renderDialog(DEGO_CT)
    await user.click(screen.getByRole('button', { name: 'Xóa kho con dòng 3' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Chưa lưu được thông tin kho: lỗi')
    expect(apiDelete).not.toHaveBeenCalled()
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiDelete).toHaveBeenCalledTimes(1))
    expect(apiDelete.mock.calls[0][0]).toBe('/api/stock/subs/13')
  })

  //  N1 (rà phần B): máy chủ đòi `warehouse.create` để thêm kho con, `warehouse.delete` để xóa; thiếu quyền mà vẫn có nút
  //  thì bấm Lưu ăn 403 giữa chừng.
  it('hides Thêm kho con on an existing site without warehouse.create', () => {
    granted = new Set(['warehouse.write', 'warehouse.delete'])
    renderDialog(DEGO_CT)
    expect(screen.queryByRole('button', { name: 'Thêm kho con' })).toBeNull()
    expect(screen.getByRole('button', { name: 'Xóa kho con dòng 3' })).toBeInTheDocument()
  })

  it('hides the delete button of saved subs without warehouse.delete, a just added row stays removable', async () => {
    granted = new Set(['warehouse.write', 'warehouse.create'])
    const { user } = renderDialog(DEGO_CT)
    expect(screen.queryByRole('button', { name: /^Xóa kho con dòng [1-6]$/ })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Thêm kho con' }))
    await user.click(screen.getByRole('button', { name: 'Xóa kho con dòng 7' }))
    expect(screen.queryByRole('textbox', { name: 'Tên cột dòng 7' })).toBeNull()
  })

  it('always offers add and delete on a new site: nothing is saved yet', () => {
    granted = new Set(['warehouse.create'])
    renderDialog(null)
    expect(screen.getByRole('button', { name: 'Thêm kho con' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Xóa kho con dòng 1' })).toBeInTheDocument()
  })

  //  G9 (rà phần B): bảng mẫu chỉ có nghĩa lúc tạo kho.
  it('shows the sub template table only when adding a site', () => {
    renderDialog(DEGO_CT)
    expect(screen.queryByText('Mẫu kho con khi tạo kho mới')).toBeNull()
  })
})
