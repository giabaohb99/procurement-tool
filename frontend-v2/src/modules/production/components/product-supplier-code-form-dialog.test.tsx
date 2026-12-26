import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ProductSupplierCode } from '../types/product-supplier-code'
import { ProductSupplierCodeFormDialog } from './product-supplier-code-form-dialog'

const state = vi.hoisted(() => ({
  create: vi.fn(),
  update: vi.fn(),
  confirm: vi.fn(),
  info: vi.fn(),
}))

vi.mock('../hooks/use-product-supplier-codes', () => ({
  useSupplierCodeMutations: () => ({
    create: { isPending: false, mutateAsync: state.create },
    update: { isPending: false, mutateAsync: state.update },
  }),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('../hooks/use-supplier-code-options', () => ({
  useSupplierCodeOptions: () => ({ supplierOptions: [{ value: '3', label: 'Cty A', hint: 'NCC01' }], unitOptions: [{ value: '5', label: 'thùng' }] }),
}))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn(), info: (m: string) => state.info(m) } }))

const pair = (patch: Partial<ProductSupplierCode> = {}): ProductSupplierCode =>
  ({
    id: 1, product_id: 7, product_code: 'X', product_name: 'Mã X', stock_unit_id: 2, stock_unit_name: 'chai', supplier_id: 3,
    supplier_code: 'NCC01', supplier_name: 'Cty A', supplier_item_code: 'A-778', supplier_item_name: 'Chai 500',
    supplier_unit_id: 5, supplier_unit_name: 'thùng', conversion_factor: '24.000000', stock_condition: 1,
    stock_condition_label: 'Dùng được', is_default: true, status: 2, status_label: 'Đã duyệt', approved_at: null,
    approved_by: null, approved_by_name: 'Nguyễn', note: '', created_at: '', updated_at: '', ...patch,
  }) as ProductSupplierCode

const renderDialog = (p: ProductSupplierCode | null) =>
  render(<ProductSupplierCodeFormDialog open onOpenChange={vi.fn()} productId={7} stockUnitName="chai" pair={p} />)

describe('ProductSupplierCodeFormDialog', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    state.confirm.mockResolvedValue(true)
  })

  it('sửa mà không đổi gì: báo Không có gì thay đổi, không gọi API', async () => {
    renderDialog(pair())
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.info).toHaveBeenCalledWith('Không có gì thay đổi'))
    expect(state.update).not.toHaveBeenCalled()
  })

  it('cặp đã duyệt đổi mã bên họ: hỏi lại rồi chỉ gửi trường đã đổi', async () => {
    state.update.mockResolvedValue(pair({ supplier_item_code: 'Z-9', status: 1 }))
    renderDialog(pair())
    fireEvent.change(screen.getByDisplayValue('A-778'), { target: { value: 'Z-9' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.update).toHaveBeenCalledTimes(1))
    expect(state.confirm.mock.calls[0][0]).toMatchObject({ message: expect.stringContaining('phải duyệt lại') })
    expect(state.update).toHaveBeenCalledWith({ id: 1, patch: { supplier_item_code: 'Z-9' } })
  })

  it('hỏi lại mà bấm Hủy thì không lưu', async () => {
    state.confirm.mockResolvedValue(false)
    renderDialog(pair())
    fireEvent.change(screen.getByDisplayValue('A-778'), { target: { value: 'Z-9' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalled())
    expect(state.update).not.toHaveBeenCalled()
  })

  it('cặp đã ngưng: mã bên họ, đơn vị, hệ số chỉ xem', () => {
    renderDialog(pair({ status: 3, status_label: 'Ngưng dùng' }))
    expect(screen.queryByDisplayValue('A-778')).not.toBeInTheDocument()
    expect(screen.getByText('A-778')).toBeInTheDocument()
    expect(screen.getByDisplayValue('Chai 500')).toBeInTheDocument()
  })

  it('thêm mà chưa chọn nhà cung cấp: báo lỗi ở ô, không gọi API', async () => {
    renderDialog(null)
    fireEvent.change(screen.getByLabelText('Mã bên họ'), { target: { value: 'A-1' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Chọn nhà cung cấp')).toBeInTheDocument()
    expect(state.create).not.toHaveBeenCalled()
  })

  it('refuses a pair without their code, and refuses clearing an existing one (duoc-CR-914)', async () => {
    const { unmount } = renderDialog(null)
    fireEvent.change(screen.getByLabelText('Mã bên họ'), { target: { value: '   ' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Mã bên họ không được để trống')).toBeInTheDocument()
    expect(state.create).not.toHaveBeenCalled()
    unmount()
    renderDialog(pair())
    fireEvent.change(screen.getByLabelText('Mã bên họ'), { target: { value: '' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Mã bên họ không được để trống')).toBeInTheDocument()
    expect(state.update).not.toHaveBeenCalled()
  })

  it('an old pair that never had a code can still save its note', async () => {
    state.update.mockResolvedValue(pair({ supplier_item_code: '', status: 1 }))
    const { container } = renderDialog(pair({ supplier_item_code: '', status: 1 }))
    const note = (container.ownerDocument.querySelector('textarea') as HTMLTextAreaElement)
    fireEvent.change(note, { target: { value: 'đợi mã' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.update).toHaveBeenCalledWith({ id: 1, patch: { note: 'đợi mã' } }))
  })

  it('ô hệ số trống: thêm ghi tự tính, sửa ghi giữ nguyên', () => {
    const { unmount } = renderDialog(null)
    expect(screen.getByPlaceholderText('Để trống = tự tính')).toBeInTheDocument()
    unmount()
    renderDialog(pair())
    expect(screen.queryByPlaceholderText('Để trống = tự tính')).not.toBeInTheDocument()
    fireEvent.change(screen.getByDisplayValue('24'), { target: { value: '' } })
    expect(screen.getByPlaceholderText('Để trống = giữ nguyên')).toBeInTheDocument()
  })

  it('khung phương trình: hai khối Bên họ bán / Kho của mình, câu kết quả và ví dụ 10 thùng', () => {
    renderDialog(pair())
    expect(screen.getByText('Bên họ bán')).toBeInTheDocument()
    expect(screen.getByText('Kho của mình')).toBeInTheDocument()
    expect(screen.getByText('1 thùng = 24 chai')).toBeInTheDocument()
    expect(screen.getByText('Mua 10 thùng → nhập kho 240 chai')).toBeInTheDocument()
    fireEvent.change(screen.getByDisplayValue('24'), { target: { value: '0,002' } })
    expect(screen.getByText('Mua 10 thùng → nhập kho 0,02 chai')).toBeInTheDocument()
  })

  it('thêm mới chưa đủ dữ liệu: ẩn câu kết quả và ví dụ, hiện lời gợi ý', () => {
    renderDialog(null)
    expect(screen.queryByText(/Mua 10/)).not.toBeInTheDocument()
    expect(screen.getByText(/Để trống thì hệ thống tự tính/)).toBeInTheDocument()
  })

  it('cặp đã ngưng: cùng khung nhưng chỉ xem, không có ô nhập hệ số, không có ví dụ', () => {
    renderDialog(pair({ status: 3, status_label: 'Ngưng dùng' }))
    expect(screen.getByText('Bên họ bán')).toBeInTheDocument()
    expect(screen.queryByLabelText('Hệ số quy đổi')).not.toBeInTheDocument()
    expect(screen.getByText('1 thùng = 24 chai')).toBeInTheDocument()
    expect(screen.queryByText(/Mua 10/)).not.toBeInTheDocument()
  })

  it('ô tình trạng hàng khi thêm chỉ có 1 đến 3, không có Chờ kiểm', () => {
    renderDialog(null)
    expect(screen.queryByText('Chờ kiểm')).not.toBeInTheDocument()
    expect(screen.getByText('Dùng được')).toBeInTheDocument()
  })
})
