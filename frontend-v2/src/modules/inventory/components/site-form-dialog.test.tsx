import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'
import type { WarehouseSite } from '../types/warehouse-site'
import { DEGO_CT, makeSub, SLIM_CT } from '../utils/warehouse-site-fixture'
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

  it('creates a site with the SiteCreate body and only the switched-on bins: code upper case, no active flag', async () => {
    const saved = { ...SLIM_CT, id: 77, code: 'KHOMOI', name: 'Kho mới' }
    apiPost.mockResolvedValue(saved)
    const { user, onSaved } = renderDialog(null)
    setText(screen.getByLabelText('Mã kho'), 'khomoi')
    setText(screen.getByLabelText('Tên kho'), ' Kho mới ')
    //  Nhà máy bật sẵn Lỗi, Chờ hủy. Đổi tên ngăn Lỗi, tắt Chờ hủy, bật Giữ hộ.
    setText(textbox('Tên ngăn Lỗi'), 'Hàng hỏng')
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' }))
    await user.click(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    const [url, body] = apiPost.mock.calls[0]
    expect(url).toBe('/api/stock/sites')
    expect(body).toMatchObject({ code: 'KHOMOI', name: 'Kho mới', warehouse_type: 1, supplier_id: null })
    expect(body).not.toHaveProperty('is_active')
    //  Không gửi ngăn Dùng được: máy chủ tự tạo. Không mã ngăn (máy gợi ý), không phân loại hàng.
    expect(body.subs).toEqual([
      { code: '', name: 'Hàng hỏng', sub_kind: 3, sort_order: 1, item_group_ids: [] },
      { code: '', name: 'Giữ hộ', sub_kind: 4, sort_order: 2, item_group_ids: [] },
    ])
    expect(onSaved).toHaveBeenCalledWith(saved)
  })

  it('keeps one Misa code at site level, with no per-bin accounting code', () => {
    renderDialog(SLIM_CT)
    expect(screen.getByLabelText('Mã kho kế toán (Misa)')).toBeInTheDocument()
    expect(screen.getByText('Một mã cho cả kho vật lý.')).toBeInTheDocument()
    expect(screen.queryByRole('textbox', { name: /Mã kho kế toán dòng/ })).toBeNull()
    expect(screen.queryByText(/Nhận phân loại hàng/)).toBeNull()
  })

  it('refills the bins from the template when the site type changes', async () => {
    const { user } = renderDialog(null)
    await user.click(screen.getByRole('combobox', { name: 'Loại địa điểm' }))
    await user.click(await screen.findByRole('option', { name: 'Thương mại' }))
    //  Còn đúng mẫu: điền lại luôn, không hỏi.
    expect(screen.queryByRole('alertdialog')).toBeNull()
    expect(textbox('Tên ngăn Lỗi')).toHaveValue('Hàng khách trả lỗi')
    expect(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' })).not.toBeChecked()
  })

  //  G4 của lượt rà phần B: trước đây đổi loại là xóa sạch chỗ đã sửa, không hỏi.
  it('asks before refilling edited bins and keeps both the type and the edits on No', async () => {
    const { user } = renderDialog(null)
    setText(textbox('Tên ngăn Lỗi'), 'Hàng hỏng')
    await user.click(screen.getByRole('combobox', { name: 'Loại địa điểm' }))
    await user.click(await screen.findByRole('option', { name: 'Thương mại' }))
    const question = await screen.findByRole('alertdialog')
    expect(question).toHaveTextContent('Điền lại theo mẫu Thương mại sẽ bỏ hết chỗ đã sửa.')
    //  Mặc định Không: con trỏ đứng ở nút Không, nhấn Enter là giữ nguyên.
    expect(screen.getByRole('button', { name: 'Không' })).toHaveFocus()
    await user.click(screen.getByRole('button', { name: 'Không' }))
    await waitFor(() => expect(question).not.toBeInTheDocument())
    expect(textbox('Tên ngăn Lỗi')).toHaveValue('Hàng hỏng')
    expect(screen.getByRole('combobox', { name: 'Loại địa điểm' })).not.toHaveTextContent('Thương mại')
  })

  it('refills edited bins from the new template on Điền lại', async () => {
    const { user } = renderDialog(null)
    setText(textbox('Tên ngăn Lỗi'), 'Hàng hỏng')
    await user.click(screen.getByRole('combobox', { name: 'Loại địa điểm' }))
    await user.click(await screen.findByRole('option', { name: 'Nơi gia công' }))
    await user.click(await screen.findByRole('button', { name: 'Điền lại' }))
    await waitFor(() => expect(screen.getByRole('switch', { name: 'Tắt ngăn Giữ hộ' })).toBeChecked())
    expect(textbox('Tên ngăn Lỗi')).toHaveValue('Lỗi')
  })

  it('lets a new site save with every bin off: the server still keeps the usable bin', async () => {
    apiPost.mockResolvedValue(SLIM_CT)
    const { user } = renderDialog(null)
    setText(screen.getByLabelText('Mã kho'), 'KHOMOI')
    setText(screen.getByLabelText('Tên kho'), 'Kho mới')
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Lỗi' }))
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1].subs).toEqual([])
  })

  it('refuses a switched-on bin without a name, before calling the server', async () => {
    const { user } = renderDialog(null)
    setText(screen.getByLabelText('Mã kho'), 'KHOMOI')
    setText(screen.getByLabelText('Tên kho'), 'Kho mới')
    setText(textbox('Tên ngăn Lỗi'), '  ')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Ngăn Lỗi: chưa có tên.')).toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('has no delete-site button, only the active switch when editing (D7)', () => {
    renderDialog(SLIM_CT)
    expect(screen.queryByRole('button', { name: /Xóa kho$/ })).toBeNull()
    expect(screen.getByRole('switch', { name: 'Đang dùng' })).toBeInTheDocument()
  })

  it('shows the server 400 about the company right under the Công ty field, with the new rule as hint (3b5145eaf)', async () => {
    apiPatch.mockRejectedValue(Object.assign(new Error('400'), { response: { status: 400 } }))
    const { user } = renderDialog({ ...SLIM_CT, company_id: 4, company_name: 'Dego Organic', subs: [] })
    const field = screen.getByText('Công ty', { selector: 'label' }).parentElement as HTMLElement
    expect(within(field).getByText(/Kho chưa có công ty thì gắn được bất cứ lúc nào/)).toBeInTheDocument()
    await user.click(within(field).getByRole('button', { name: 'Xóa lựa chọn' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await within(field).findByRole('alert')).toHaveTextContent('lỗi')
    //  Không khóa ô phía giao diện (giao diện không biết kho đã có phiếu hay chưa): hộp vẫn sửa, vẫn lưu lại được.
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeEnabled()
  })

  it('a 400 without a company change stays in the dialog error list, not under the company field', async () => {
    apiPatch.mockRejectedValue(Object.assign(new Error('400'), { response: { status: 400 } }))
    const { user } = renderDialog({ ...SLIM_CT, company_id: 4, company_name: 'Dego Organic', subs: [] })
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Chưa lưu được thông tin kho: lỗi')).toBeInTheDocument()
    const field = screen.getByText('Công ty', { selector: 'label' }).parentElement as HTMLElement
    expect(within(field).queryByRole('alert')).toBeNull()
  })

  it('lets an old site with no sub yet save its information', async () => {
    apiPatch.mockResolvedValue({ ...SLIM_CT, subs: [] })
    const { user } = renderDialog({ ...SLIM_CT, subs: [] })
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

  it('edits with the SiteUpdate body: no code, no type, then sends the bin changes', async () => {
    apiPatch.mockImplementation((url: string) => Promise.resolve(url.startsWith('/api/stock/sites/') ? SLIM_CT : SLIM_CT.subs[2]))
    const { user } = renderDialog(SLIM_CT)
    //  Mã và loại địa điểm khóa sau khi tạo: không có ô nhập.
    expect(screen.queryByRole('textbox', { name: 'Mã kho' })).toBeNull()
    setText(screen.getByLabelText('Tên kho'), 'Dego Cần Thơ 2')
    //  Chờ hủy (id 43) trống: tắt được, gửi ngừng dùng chứ không xóa.
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(2))
    const [siteUrl, siteBody] = apiPatch.mock.calls[0]
    expect(siteUrl).toBe('/api/stock/sites/40')
    expect(siteBody).toMatchObject({ name: 'Dego Cần Thơ 2', is_active: true })
    expect(siteBody).not.toHaveProperty('code')
    expect(siteBody).not.toHaveProperty('warehouse_type')
    expect(apiPatch.mock.calls[1]).toEqual(['/api/stock/subs/43', { is_active: false }])
    expect(apiDelete).not.toHaveBeenCalled()
  })

  it('shows the server refusal inside the dialog, naming the bin', async () => {
    apiPatch.mockResolvedValueOnce(SLIM_CT).mockRejectedValueOnce(new Error('400'))
    const { user } = renderDialog(SLIM_CT)
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Ngăn Chờ hủy: lỗi')
  })

  it('blocks a bad email before sending', async () => {
    const { user } = renderDialog(SLIM_CT)
    setText(screen.getByLabelText('Email'), 'kho-at-dego')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText(/Email chưa đúng dạng/)).toBeInTheDocument()
    expect(apiPatch).not.toHaveBeenCalled()
  })

  it('saves once on a double click', async () => {
    let release: (value: WarehouseSite) => void = () => {}
    apiPatch.mockImplementation(() => new Promise<WarehouseSite>((resolve) => (release = resolve)))
    const { user } = renderDialog(SLIM_CT)
    const save = screen.getByRole('button', { name: 'Lưu' })
    await user.dblClick(save)
    release(SLIM_CT)
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
  })

  //  C2 (rà phần B): lưu dừng giữa chừng thì bấm Lưu lần nữa không được tạo lại ngăn đã tạo, không gửi lại việc đã xong.
  it('after a save stopped half way, saving again neither resends the done rename nor skips the rest', async () => {
    const madeHeld = makeSub({ id: 90, code: 'DEGOCT2G', name: 'Giữ hộ', sub_kind: 4, sort_order: 4 })
    //  Lượt 1: sửa kho xong, đổi tên Lỗi xong, tắt Chờ hủy hỏng (400). Lượt 2: mọi việc còn lại xong.
    apiPatch
      .mockResolvedValueOnce(SLIM_CT)
      .mockResolvedValueOnce({ ...SLIM_CT.subs[1], name: 'Hàng hỏng' })
      .mockRejectedValueOnce(new Error('400'))
      .mockResolvedValue(SLIM_CT)
    apiPost.mockResolvedValue(madeHeld)
    const { user } = renderDialog(SLIM_CT)
    setText(textbox('Tên ngăn Lỗi'), 'Hàng hỏng')
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' }))
    await user.click(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Ngăn Chờ hủy: lỗi')
    expect(apiPost).not.toHaveBeenCalled()

    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    const subPatches = apiPatch.mock.calls.filter(([url]) => String(url).startsWith('/api/stock/subs/')).map(([url]) => url)
    expect(subPatches).toEqual(['/api/stock/subs/42', '/api/stock/subs/43', '/api/stock/subs/43'])
    expect(apiPost.mock.calls[0][1]).toMatchObject({ code: '', name: 'Giữ hộ', sub_kind: 4, sort_order: 4 })
  })

  //  N1 (rà phần B): máy chủ đòi `warehouse.create` để thêm ngăn của kho đã có.
  it('cannot switch on a brand-new bin on an existing site without warehouse.create', () => {
    granted = new Set(['warehouse.write'])
    renderDialog(SLIM_CT)
    expect(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' })).toBeDisabled()
  })

  it('always lets a new site switch bins on: nothing is saved yet', () => {
    granted = new Set(['warehouse.create'])
    renderDialog(null)
    expect(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' })).toBeEnabled()
  })

  //  G9 (rà phần B): mẫu chỉ có nghĩa lúc tạo kho.
  it('shows the bin template only when adding a site', () => {
    renderDialog(SLIM_CT)
    expect(screen.queryByText(/Mẫu khi tạo kho mới/)).toBeNull()
  })
})
