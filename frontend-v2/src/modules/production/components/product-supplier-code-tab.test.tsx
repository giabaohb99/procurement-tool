import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ProductSupplierCode } from '../types/product-supplier-code'
import { ProductSupplierCodeTab } from './product-supplier-code-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  list: { items: [] as unknown[], total: 0 },
  enabled: [] as Array<boolean | undefined>,
  approve: vi.fn(),
  remove: vi.fn(),
  stop: vi.fn(),
  confirm: vi.fn(),
  mutationHookCalls: 0,
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-product-supplier-codes', () => ({
  useProductSupplierCodes: (_p: unknown, opts: { enabled?: boolean }) => {
    state.enabled.push(opts.enabled)
    return { data: state.list, isLoading: false, isError: false, refetch: vi.fn() }
  },
  useSupplierCodeMutations: () => {
    state.mutationHookCalls += 1
    return {
    approve: { isPending: false, mutateAsync: state.approve },
    create: { isPending: false, mutateAsync: vi.fn() },
    update: { isPending: false, mutateAsync: vi.fn() },
    remove: { isPending: false, mutateAsync: state.remove },
    setDefault: { isPending: false, mutateAsync: vi.fn() },
    stop: { isPending: false, mutateAsync: state.stop },
    reopen: { isPending: false, mutateAsync: vi.fn() },
    }
  },
}))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('../hooks/use-supplier-code-options', () => ({ useSupplierCodeOptions: () => ({ supplierOptions: [], unitOptions: [] }) }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn(), info: vi.fn() } }))

const pair = (patch: Partial<ProductSupplierCode> = {}): ProductSupplierCode =>
  ({
    id: 1, product_id: 7, product_code: 'X', product_name: 'Mã X', stock_unit_id: 2, stock_unit_name: 'chai', supplier_id: 3,
    supplier_code: 'NCC01', supplier_name: 'Cty A', supplier_item_code: 'A-778', supplier_item_name: 'Chai 500',
    supplier_unit_id: 5, supplier_unit_name: 'thùng', conversion_factor: '24.000000', stock_condition: 1,
    stock_condition_label: 'Dùng được', is_default: true, status: 1, status_label: 'Chờ duyệt', approved_at: null,
    approved_by: null, approved_by_name: '', note: '', created_at: '', updated_at: '', ...patch,
  }) as ProductSupplierCode

const renderTab = () =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <ProductSupplierCodeTab productId={7} stockUnitName="chai" />
      </MemoryRouter>
    </QueryClientProvider>,
  )

describe('ProductSupplierCodeTab', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    state.perms = new Set(['supplier.read', 'product_supplier_code.read'])
    state.list = { items: [pair(), pair({ id: 2, supplier_item_code: 'B-12', status: 2, status_label: 'Hiệu lực', is_default: false })], total: 2 }
    state.enabled = []
    state.mutationHookCalls = 0
    state.confirm.mockResolvedValue(true)
  })

  it('thiếu product_supplier_code.read: báo thiếu quyền và hook tắt', () => {
    state.perms = new Set(['product_supplier_code.write'])
    renderTab()
    expect(screen.getByText('Bạn chưa được cấp quyền xem mã nhà cung cấp.')).toBeInTheDocument()
    expect(state.enabled.every((e) => e === false)).toBe(true)
  })

  it('chỉ đọc: hiện cặp và câu quy đổi, không có nút Thêm hay ô tick', () => {
    renderTab()
    expect(screen.getAllByText('1 thùng = 24 chai').length).toBeGreaterThan(0)
    expect(screen.queryByRole('button', { name: /Thêm cặp mã/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('checkbox')).not.toBeInTheDocument()
  })

  it('có product_supplier_code.write cùng quyền đọc nhà cung cấp và đơn vị tính: có nút Thêm cặp mã', () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'unit.read', 'product_supplier_code.write'])
    renderTab()
    expect(screen.getByRole('button', { name: /Thêm cặp mã/ })).toBeInTheDocument()
  })

  it('thiếu quyền đọc đơn vị tính hoặc nhà cung cấp thì không có nút Thêm (hộp sẽ ăn 403)', () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.write'])
    const { unmount } = renderTab()
    expect(screen.queryByRole('button', { name: /Thêm cặp mã/ })).not.toBeInTheDocument()
    unmount()
    state.perms = new Set(['product_supplier_code.read', 'unit.read', 'product_supplier_code.write'])
    renderTab()
    expect(screen.queryByRole('button', { name: /Thêm cặp mã/ })).not.toBeInTheDocument()
  })

  it('chỉ dựng MỘT bộ mutation cho cả bảng, không mỗi dòng một bộ', () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.write', 'product_supplier_code.approve'])
    state.list = { items: [pair(), pair({ id: 2 }), pair({ id: 3 }), pair({ id: 4 })], total: 4 }
    renderTab()
    expect(state.mutationHookCalls).toBeLessThan(4)
  })

  it('bấm Xóa ở hai dòng khác nhau: dòng sau không chạy song song với dòng trước', async () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.write'])
    state.list = { items: [pair({ id: 1 }), pair({ id: 2, supplier_item_code: 'B-12', is_default: false })], total: 2 }
    state.remove.mockReturnValue(new Promise(() => {})) // dòng đầu chưa xong
    const user = userEvent.setup()
    renderTab()
    for (const name of [/Thao tác cặp NCC01 A-778/, /Thao tác cặp NCC01 B-12/]) {
      await user.click(screen.getByRole('button', { name }))
      await user.click(await screen.findByRole('menuitem', { name: 'Xóa' }))
      await waitFor(() => expect(state.confirm).toHaveBeenCalled())
      state.confirm.mockClear()
    }
    await waitFor(() => expect(state.remove).toHaveBeenCalledTimes(1))
    expect(state.remove).toHaveBeenCalledWith(1)
  })

  it('Ngưng: một hộp ghi chú chung của tab, gửi đúng dòng đã chọn', async () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.write'])
    state.stop.mockResolvedValue({})
    const user = userEvent.setup()
    renderTab()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    await user.click(screen.getAllByRole('button', { name: /Thao tác cặp/ })[1])
    await user.click(await screen.findByRole('menuitem', { name: 'Ngưng' }))
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByRole('textbox'), 'hết hàng')
    await user.click(within(dialog).getByRole('button', { name: 'Ngưng' }))
    await waitFor(() => expect(state.stop).toHaveBeenCalledWith({ id: 2, note: 'hết hàng' }))
  })

  it('duyệt nhiều cặp hỏi lại; Hủy thì không duyệt và giữ tick; duyệt một dòng bằng menu không hỏi', async () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.approve'])
    state.list = { items: [pair({ id: 1 }), pair({ id: 3, supplier_item_code: 'C-3' })], total: 2 }
    state.approve.mockResolvedValue({ approved: [1, 3], skipped: [], approved_count: 2, skipped_count: 0 })
    state.confirm.mockResolvedValueOnce(false)
    const user = userEvent.setup()
    renderTab()
    await user.click(screen.getByRole('checkbox', { name: 'Chọn cả trang' }))
    await user.click(screen.getByRole('button', { name: 'Duyệt 2 cặp đã chọn' }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalledWith(expect.objectContaining({ message: 'Duyệt 2 cặp đã chọn?' })))
    expect(state.approve).not.toHaveBeenCalled()
    expect(screen.getByRole('button', { name: 'Duyệt 2 cặp đã chọn' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Duyệt 2 cặp đã chọn' }))
    await waitFor(() => expect(state.approve).toHaveBeenCalledWith([1, 3]))
    state.confirm.mockClear()
    await user.click(screen.getAllByRole('button', { name: /Thao tác cặp/ })[0])
    await user.click(await screen.findByRole('menuitem', { name: 'Duyệt' }))
    await waitFor(() => expect(state.approve).toHaveBeenCalledWith([1]))
    expect(state.confirm).not.toHaveBeenCalled()
  })

  it('duyệt lô lỗi 400: hiện NGUYÊN chuỗi, giữ tick, không gọi lại', async () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.approve'])
    const message = 'Cặp id 2 đã ngưng dùng; Không có cặp mã id 9 (và 3 lỗi nữa)'
    state.approve.mockRejectedValue({ response: { status: 400, data: { error: { message } } }, message })
    renderTab()
    const ticks = screen.getAllByRole('checkbox', { name: /Chọn NCC01/ })
    expect(ticks).toHaveLength(1) // chỉ dòng Chờ duyệt có ô tick
    fireEvent.click(ticks[0])
    fireEvent.click(screen.getByRole('button', { name: 'Duyệt 1 cặp đã chọn' }))
    expect(await screen.findByText(/\(và 3 lỗi nữa\)/)).toBeInTheDocument()
    expect(screen.getByText(/Không có cặp mã id 9/)).toBeInTheDocument()
    expect(state.approve).toHaveBeenCalledWith([1])
    expect(screen.getByRole('button', { name: 'Duyệt 1 cặp đã chọn', hidden: true })).toBeInTheDocument() // tick còn giữ (nền sau hộp bị ẩn khỏi cây truy cập)
  })

  it('chưa tick thì nút Duyệt tắt, bấm đúp lúc duyệt chỉ gọi một lần', async () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.approve'])
    state.approve.mockResolvedValue({ approved: [1], skipped: [], approved_count: 1, skipped_count: 0 })
    renderTab()
    expect(screen.getByRole('button', { name: 'Duyệt 0 cặp đã chọn' })).toBeDisabled()
    fireEvent.click(screen.getByRole('checkbox', { name: /Chọn NCC01/ }))
    const button = screen.getByRole('button', { name: 'Duyệt 1 cặp đã chọn' })
    fireEvent.click(button)
    fireEvent.click(button)
    await waitFor(() => expect(state.approve).toHaveBeenCalledTimes(1))
  })

  it('searches supplier and their code or name without accents, and tells no match from no data', () => {
    renderTab()
    const box = screen.getByRole('textbox', { name: 'Tìm cặp mã' })
    fireEvent.change(box, { target: { value: 'cty b-12' } })
    expect(screen.getByText('B-12')).toBeInTheDocument()
    expect(screen.queryByText('A-778')).toBeNull()
    fireEvent.change(box, { target: { value: 'khong co' } })
    expect(screen.getByText('Không có cặp mã nào khớp bộ lọc.')).toBeInTheDocument()
    fireEvent.change(box, { target: { value: '   ' } })
    expect(screen.getByText('A-778')).toBeInTheDocument()
  })

  it('narrows by status and by the extra filters, and never approves a ticked pair that got filtered out', async () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.approve'])
    state.list = { items: [pair(), pair({ id: 2, supplier_item_code: 'B-12', supplier_unit_id: 6, supplier_unit_name: 'bao' })], total: 2 }
    const user = userEvent.setup()
    renderTab()
    await user.click(screen.getByRole('checkbox', { name: 'Chọn cả trang' }))
    expect(screen.getByRole('button', { name: 'Duyệt 2 cặp đã chọn' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /Lọc thêm/ }))
    await user.click(screen.getByRole('combobox', { name: 'Đơn vị bên họ' }))
    await user.click(await screen.findByRole('option', { name: 'bao (1)' }))
    expect(screen.queryByText('A-778')).toBeNull()
    expect(screen.getByRole('button', { name: 'Duyệt 1 cặp đã chọn', hidden: true })).toBeInTheDocument()
  })

  //  Tick rồi mới gõ tìm: cặp bị ẩn không được duyệt theo.
  it('drops hidden pairs from the approval batch while searching', () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.approve'])
    state.list = { items: [pair(), pair({ id: 2, supplier_item_code: 'B-12' })], total: 2 }
    renderTab()
    for (const c of screen.getAllByRole('checkbox', { name: /NCC01/ })) fireEvent.click(c)
    expect(screen.getByRole('button', { name: 'Duyệt 2 cặp đã chọn' })).toBeInTheDocument()
    fireEvent.change(screen.getByRole('textbox', { name: 'Tìm cặp mã' }), { target: { value: 'b-12' } })
    expect(screen.getByRole('button', { name: 'Duyệt 1 cặp đã chọn' })).toBeInTheDocument()
  })

  it('says when only the first 200 pairs are loaded', () => {
    state.list = { items: [pair()], total: 345 }
    renderTab()
    expect(screen.getByText('(hiện 200 / 345 cặp đầu)')).toBeInTheDocument()
  })
})
