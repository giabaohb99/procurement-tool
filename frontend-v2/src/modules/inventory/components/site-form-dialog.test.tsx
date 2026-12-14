import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { WarehouseSite } from '../types/warehouse-site'
import { DEGO_CT } from '../utils/warehouse-site-fixture'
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
    </QueryClientProvider>,
  )
  return { user: userEvent.setup(), onSaved }
}

beforeEach(() => {
  apiGet.mockReset().mockResolvedValue({ items: [], total: 0 })
  apiPost.mockReset()
  apiPatch.mockReset()
  apiDelete.mockReset()
  granted = new Set(['warehouse.write', 'warehouse.create'])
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
    await user.type(screen.getByLabelText('Mã kho'), 'khomoi')
    await user.type(screen.getByLabelText('Tên kho'), ' Kho mới ')
    //  Sửa bảng mẫu trước khi lưu: đổi tên dòng 2, xóa dòng 3 (Bán thành phẩm), gõ mã dòng 1.
    const second = screen.getByRole('textbox', { name: 'Tên cột dòng 2' })
    await user.clear(second)
    await user.type(second, 'Bao bì nhựa')
    await user.click(screen.getByRole('button', { name: 'Xóa kho con dòng 3' }))
    await user.type(screen.getByRole('textbox', { name: 'Mã kho con dòng 1' }), 'khomoinl')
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
    const names = screen.getAllByRole('textbox', { name: /^Tên cột dòng/ }).map((box) => (box as HTMLInputElement).value)
    expect(names).toEqual(['Thành phẩm', 'Hàng khách trả lỗi', 'Hủy'])
  })

  it('refuses a new site with every sub row removed instead of letting the server fall back to the template', async () => {
    const { user } = renderDialog(null)
    await user.type(screen.getByLabelText('Mã kho'), 'KHOMOI')
    await user.type(screen.getByLabelText('Tên kho'), 'Kho mới')
    for (let row = 7; row >= 1; row -= 1) await user.click(screen.getByRole('button', { name: `Xóa kho con dòng ${row}` }))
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
    const name = screen.getByLabelText('Tên kho')
    await user.clear(name)
    await user.type(name, 'Dego Cần Thơ 2')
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
    await user.type(screen.getByLabelText('Email'), 'kho-at-dego')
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
})
