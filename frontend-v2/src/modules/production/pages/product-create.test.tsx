import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeAll, beforeEach, expect, it, vi } from 'vitest'

import { apiGet, apiPatch, apiPost } from '@/core/api'
import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'
import { PRODUCT_CRUD_CONFIG } from '../config/product-crud'
import { productionModule } from '../routes'

vi.mock('@/core/api', () => ({
  apiPatch: vi.fn(),
  apiPost: vi.fn(),
  apiGet: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

type CodeCheck = { code: string; exists: boolean; product_id: number | null; product_code: string; product_name: string }

let existing: Record<string, CodeCheck> = {}
let suggestion: string | null = null

//  Nạp sẵn trang Thêm một lần; để bài đầu tự nạp thì có lúc vượt trần thời gian của từng bài.
beforeAll(async () => {
  await import('./product-create-page')
}, 60_000)

beforeEach(() => {
  vi.mocked(apiPost).mockReset()
  vi.mocked(apiPatch).mockReset()
  existing = {}
  suggestion = null
  vi.mocked(apiGet).mockImplementation(async (url: string, config?: unknown) => {
    const params = (config as { params?: Record<string, string> } | undefined)?.params ?? {}
    if (url === '/api/products/code-check') {
      return existing[params.code] ?? { code: params.code, exists: false, product_id: null, product_code: '', product_name: '' }
    }
    if (url === '/api/products/code-suggestion') return { code: suggestion, prefix: null, basis: null }
    if (url === '/api/item-groups') {
      return { items: [{ name: 'Nắp Hdpe' }, { name: 'NL NK' }, { name: 'Hàng sẵn kho ncc' }] }
    }
    if (url === '/api/units') return { items: [{ name: 'Cái' }] }
    return []
  })
})

async function renderCreatePage(search = '', state?: unknown) {
  const path = PRODUCT_CRUD_CONFIG.createRoute ?? ''
  const router = createMemoryRouter(
    [
      ...productionModule.routes.filter((route) => route.path === path),
      { path: '/production/products/:id', element: <div>Chi tiết sản phẩm</div> },
    ],
    { initialEntries: [path] },
  )
  await router.navigate(path + search, { replace: true, state })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
      <ConfirmDialogHost />
    </QueryClientProvider>,
  )
  return router
}

async function pickRole(user: ReturnType<typeof userEvent.setup>, label: string) {
  //  Trang nạp lười: lần chọn đầu có thể tới trước khi biểu mẫu dựng xong.
  await user.click(await screen.findByRole('combobox', { name: /Loại mã/ }))
  await user.click(await screen.findByRole('option', { name: label }))
}

async function pickUnit(user: ReturnType<typeof userEvent.setup>) {
  await user.click(screen.getByText('Chọn ĐVT'))
  await user.click(await screen.findByText('Cái'))
}

it('mở trang thêm sản phẩm và chuyển sang chi tiết sau khi tạo', async () => {
  const user = userEvent.setup()
  expect(PRODUCT_CRUD_CONFIG.createRoute).toBe('/production/products/new')
  const router = await renderCreatePage()
  await screen.findByRole('heading', { name: 'Thêm sản phẩm' })
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(screen.getByText('Tải ảnh lên')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /Danh sách/ })).toHaveAttribute('href', '/production/products')
  vi.mocked(apiPost)
    .mockResolvedValueOnce({ id: 42 })
    .mockResolvedValueOnce([{ id: 71 }, { id: 72 }])
  vi.spyOn(URL, 'createObjectURL').mockReturnValueOnce('blob:a').mockReturnValueOnce('blob:b')
  await pickRole(user, 'Vật tư bao bì')
  await user.type(screen.getByLabelText(/Mã hàng/), 'SP001')
  await user.type(screen.getByLabelText(/Tên hàng/), 'Chai 500 ml')
  await pickUnit(user)
  const a = new File(['a'], 'a.jpg', { type: 'image/jpeg' })
  const b = new File(['b'], 'b.jpg', { type: 'image/jpeg' })
  await user.upload(screen.getByLabelText('Chọn ảnh sản phẩm'), [a, b])
  await user.click(screen.getByText('Đặt làm đại diện'))
  expect(screen.getAllByRole('img')[0]).toHaveAttribute('alt', 'b.jpg')
  expect(apiPost).not.toHaveBeenCalled()
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  //  bao-CR-810: hỏi lại trước khi tạo, nói rõ mã không sửa được.
  expect(await screen.findByText('Mã hàng không sửa được sau khi tạo. Tạo mã SP001?')).toBeInTheDocument()
  expect(apiPost).not.toHaveBeenCalled()
  await user.click(screen.getByRole('button', { name: 'Tạo mã' }))
  await screen.findByText('Chi tiết sản phẩm')
  const body = vi.mocked(apiPost).mock.calls[1][1] as FormData
  expect(body.get('entity_id')).toBe('42')
  expect(body.getAll('files')).toEqual([b, a])
  expect(apiPatch).toHaveBeenCalledWith('/api/attachments/reorder', {
    entity: 'product',
    entity_id: 42,
    ordered_link_ids: [71, 72],
  })
  expect(router.state.location.pathname).toBe('/production/products/42')
  expect(vi.mocked(apiPost).mock.calls[0]?.[1]).toMatchObject({ code: 'SP001', name: 'Chai 500 ml', item_role: 1 })
})

it('blocks create until a code type is chosen, and the create list has no Unclassified option', async () => {
  const user = userEvent.setup()
  await renderCreatePage()
  await screen.findByRole('heading', { name: 'Thêm sản phẩm' })
  await user.type(screen.getByLabelText(/Mã hàng/), 'VT001')
  await user.type(screen.getByLabelText(/Tên hàng/), 'Vật tư')
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  expect(await screen.findByText('Loại mã là bắt buộc')).toBeInTheDocument()
  expect(apiPost).not.toHaveBeenCalled()
  expect(screen.queryByText('Mã hàng không sửa được sau khi tạo. Tạo mã VT001?')).toBeNull()
  await user.click(screen.getByRole('combobox', { name: /Loại mã/ }))
  expect(await screen.findByRole('option', { name: 'Thành phẩm' })).toBeInTheDocument()
  expect(screen.queryByRole('option', { name: 'Chưa phân loại' })).toBeNull()
})

it('upper-cases the code and strips every space while typing, including pasted ones', async () => {
  const user = userEvent.setup()
  await renderCreatePage()
  const input = await screen.findByLabelText(/Mã hàng/)
  await user.type(input, ' thu kho 01 ')
  expect(input).toHaveValue('THUKHO01')
  await user.clear(input)
  await user.click(input)
  await user.paste('nap\t0190 ')
  expect(input).toHaveValue('NAP0190')
})

it('hides the two Used-for-finished-goods fields when the code type is Finished goods', async () => {
  const user = userEvent.setup()
  await renderCreatePage()
  await screen.findByRole('heading', { name: 'Thêm sản phẩm' })
  expect(screen.getByLabelText('Dùng cho thành phẩm (mã)')).toBeInTheDocument()
  expect(screen.getByLabelText('Dùng cho thành phẩm (tên)')).toBeInTheDocument()
  expect(screen.queryByText('Mã HH (thành phẩm)')).toBeNull()
  await pickRole(user, 'Thành phẩm')
  expect(screen.queryByLabelText('Dùng cho thành phẩm (mã)')).toBeNull()
  expect(screen.queryByLabelText('Dùng cho thành phẩm (tên)')).toBeNull()
  await pickRole(user, 'Vật tư bao bì')
  expect(screen.getByLabelText('Dùng cho thành phẩm (mã)')).toBeInTheDocument()
})

it('reports a duplicate under the field on blur with the existing name and a link, and blocks create', async () => {
  const user = userEvent.setup()
  existing.NAP0189 = { code: 'NAP0189', exists: true, product_id: 7, product_code: 'NAP0189', product_name: 'Nắp xanh dương nhạt' }
  await renderCreatePage()
  await pickRole(user, 'Vật tư bao bì')
  await user.type(screen.getByLabelText(/Mã hàng/), 'nap0189')
  await user.type(screen.getByLabelText(/Tên hàng/), 'Thử')
  expect(await screen.findByText(/Mã NAP0189 đã có: Nắp xanh dương nhạt/)).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Mở mã này' })).toHaveAttribute('href', '/production/products/7')
  //  Gõ khác đi thì câu cũ tự tắt.
  await user.type(screen.getByLabelText(/Mã hàng/), '9')
  expect(screen.queryByText(/Mã NAP0189 đã có/)).toBeNull()
  await user.type(screen.getByLabelText(/Mã hàng/), '{Backspace}')
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  expect(await screen.findByText(/Mã NAP0189 đã có: Nắp xanh dương nhạt/)).toBeInTheDocument()
  expect(screen.queryByText(/Tạo mã NAP0189\?/)).toBeNull()
  expect(apiPost).not.toHaveBeenCalled()
})

it('offers the next code when the server can infer one, and shows nothing when it cannot', async () => {
  const user = userEvent.setup()
  await renderCreatePage()
  await screen.findByRole('heading', { name: 'Thêm sản phẩm' })
  await pickRole(user, 'Phí, dịch vụ')
  await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/products/code-suggestion', { params: { item_role: '5' } }))
  expect(screen.queryByText(/Gợi ý mã kế tiếp/)).toBeNull()
  suggestion = 'NAP0190'
  await pickRole(user, 'Vật tư bao bì')
  expect(await screen.findByText('NAP0190')).toBeInTheDocument()
  await user.click(screen.getByRole('button', { name: 'Dùng mã này' }))
  expect(screen.getByLabelText(/Mã hàng/)).toHaveValue('NAP0190')
  expect(screen.queryByRole('button', { name: 'Dùng mã này' })).toBeNull()
})

it('blocks create without a unit, and flags strange characters in the code while typing', async () => {
  const user = userEvent.setup()
  await renderCreatePage()
  await pickRole(user, 'Vật tư bao bì')
  const code = screen.getByLabelText(/Mã hàng/)
  await user.type(code, 'nắp01')
  expect(screen.getByText(/Mã hàng chỉ gồm chữ không dấu/)).toBeInTheDocument()
  await user.type(screen.getByLabelText(/Tên hàng/), 'Nắp')
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  expect(await screen.findByText('Đơn vị tính là bắt buộc')).toBeInTheDocument()
  await user.clear(code)
  await user.type(code, 'nap01')
  expect(screen.queryByText(/Mã hàng chỉ gồm chữ không dấu/)).toBeNull()
  expect(apiPost).not.toHaveBeenCalled()
})

it('cancelling the confirmation keeps the form and sends nothing', async () => {
  const user = userEvent.setup()
  await renderCreatePage()
  await pickRole(user, 'Nguyên liệu')
  await user.type(screen.getByLabelText(/Mã hàng/), 'NL001')
  await user.type(screen.getByLabelText(/Tên hàng/), 'Hoạt chất')
  await pickUnit(user)
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  await user.click(await screen.findByRole('button', { name: 'Xem lại' }))
  expect(apiPost).not.toHaveBeenCalled()
  expect(screen.getByLabelText(/Mã hàng/)).toHaveValue('NL001')
})

const MATERIAL = {
  id: 1, code: 'chat_lieu', name: 'Chất liệu', data_type: 4, unit_id: null, unit_name: '', is_active: true, sort_order: 1,
  options: [{ id: 11, attribute_id: 1, code: 'hdpe', label: 'Chai HDPE', sort_order: 0, is_active: true }, { id: 12, attribute_id: 1, code: 'pet', label: 'PET', sort_order: 1, is_active: true }],
}
const COLOR = {
  ...MATERIAL, id: 2, code: 'mau_sac', name: 'Màu sắc',
  options: [{ id: 21, attribute_id: 2, code: 'trang', label: 'Trắng', sort_order: 0, is_active: true }],
}

/** Mã gốc số 9 cho các bài nhân bản. */
function serveSource() {
  const fallback = vi.mocked(apiGet).getMockImplementation()
  vi.mocked(apiGet).mockImplementation(async (url: string, config?: unknown) => {
    if (url === '/api/products/9') {
      return { id: 9, code: 'CH009', name: 'Chai cũ', item_role: 1, item_group: 'Chai', unit: 'Cái', brand_id: 0, trade_name: 'Chai thương mại' }
    }
    if (url === '/api/products/9/attributes') {
      return {
        product_id: 9, item_group_id: 5,
        items: [
          { ...MATERIAL, in_group_set: true, value: { option_id: 11 } },
          { ...COLOR, in_group_set: true, value: { option_id: 21 } },
          { ...COLOR, id: 3, name: 'Đã ngưng', is_active: false, in_group_set: false, value: { option_id: 21 } },
        ],
      }
    }
    if (url === '/api/attributes') return { items: [MATERIAL, COLOR] }
    return fallback?.(url, config as never)
  })
}

it('copies everything but the code, and lets the change made on the source page win', async () => {
  const user = userEvent.setup()
  serveSource()
  await renderCreatePage('?from=9', { attributeDrafts: { 1: { optionId: 12 } } })
  expect(await screen.findByText(/Đã chép thông tin từ CH009/)).toBeInTheDocument()
  expect(screen.getByLabelText(/Mã hàng/)).toHaveValue('')
  expect(screen.getByLabelText('Tên thương mại')).toHaveValue('Chai thương mại')
  //  Tên chép từ mã cũ là chữ người gõ: chỉ gợi ý, không đè.
  expect(await screen.findByText('Chai PET trắng')).toBeInTheDocument()
  expect(screen.getByLabelText(/Tên hàng/)).toHaveValue('Chai cũ')
  await user.click(screen.getByRole('button', { name: 'Dùng tên này' }))
  await user.type(screen.getByLabelText(/Mã hàng/), 'CH010')
  vi.mocked(apiPost).mockResolvedValueOnce({ id: 10 })
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  await user.click(await screen.findByRole('button', { name: 'Tạo mã' }))
  await screen.findByText('Chi tiết sản phẩm')
  expect(vi.mocked(apiPost).mock.calls[0]?.[1]).toMatchObject({ code: 'CH010', name: 'Chai PET trắng', item_group: 'Chai', trade_name: 'Chai thương mại' })
  expect(apiPatch).toHaveBeenCalledWith('/api/products/10/attributes', { items: [{ attribute_id: 1, option_id: 12 }, { attribute_id: 2, option_id: 21 }] })
})

it('says so instead of opening an empty form when the source cannot be read', async () => {
  const fallback = vi.mocked(apiGet).getMockImplementation()
  vi.mocked(apiGet).mockImplementation(async (url: string, config?: unknown) => {
    if (url.startsWith('/api/products/9')) throw new Error('404')
    return fallback?.(url, config as never)
  })
  await renderCreatePage('?from=9')
  expect(await screen.findByText('Không mở được mã gốc để nhân bản')).toBeInTheDocument()
})

it('create-and-continue stays on a blank form that keeps only the code type and group', async () => {
  const user = userEvent.setup()
  serveSource()
  const router = await renderCreatePage('?from=9')
  await user.type(await screen.findByLabelText(/Mã hàng/), 'CH011')
  vi.mocked(apiPost).mockResolvedValueOnce({ id: 11 })
  await user.click(screen.getByRole('button', { name: 'Tạo và thêm tiếp' }))
  await user.click(await screen.findByRole('button', { name: 'Tạo mã' }))
  await waitFor(() => expect(screen.getByLabelText(/Tên hàng/)).toHaveValue(''))
  expect(router.state.location.pathname + router.state.location.search).toBe('/production/products/new')
  expect(screen.getByLabelText(/Mã hàng/)).toHaveValue('')
  expect(screen.getByLabelText(/Mã hàng/)).toHaveFocus()
  expect(screen.getByLabelText('Tên thương mại')).toHaveValue('')
  expect(screen.getByRole('combobox', { name: /Loại mã/ })).toHaveTextContent('Vật tư bao bì')
  expect(screen.queryByText(/Đã chép thông tin/)).toBeNull()
})

//  Trình duyệt cho phím Enter ăn vào nút submit ĐẦU TIÊN của form; nút phụ đứng trước nên không được là nút submit.
it('keeps the plain create as the only submit button, so Enter never means create-and-continue', async () => {
  await renderCreatePage()
  expect(await screen.findByRole('button', { name: 'Tạo và thêm tiếp' })).toHaveAttribute('type', 'button')
  expect(screen.getByRole('button', { name: 'Tạo sản phẩm' })).toHaveAttribute('type', 'submit')
})
