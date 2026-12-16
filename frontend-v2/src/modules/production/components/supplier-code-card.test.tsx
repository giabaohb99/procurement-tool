import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type { ProductSupplierCode } from '../types/product-supplier-code'
import { SupplierCodeCard } from './supplier-code-card'

const pair = (patch: Partial<ProductSupplierCode> = {}): ProductSupplierCode =>
  ({
    id: 1, product_id: 5, product_code: 'NL1', product_name: 'Nguyên liệu 1', stock_unit_id: 3, stock_unit_name: 'Kg', supplier_id: 1,
    supplier_code: 'Cẩm Hùng', supplier_name: 'CÔNG TY TNHH BAO BÌ CẨM HÙNG', supplier_item_code: 'A1', supplier_item_name: 'NL1 đóng bao 25 kg',
    supplier_unit_id: 24, supplier_unit_name: 'Bao', conversion_factor: 25, stock_condition: 1, stock_condition_label: 'Dùng được',
    is_default: true, status: 2, status_label: 'Đã duyệt', approved_at: null, approved_by: null, approved_by_name: '', note: '',
    created_at: '', updated_at: '', ...patch,
  }) as ProductSupplierCode

const renderCard = (ui: React.ReactElement) => render(<MemoryRouter>{ui}</MemoryRouter>)

describe('SupplierCodeCard', () => {
  it('hiện nhà cung cấp, mã bên họ, trạng thái, mặc định, quy đổi và tên hàng', () => {
    renderCard(<SupplierCodeCard pair={pair()} />)
    expect(screen.getByText('Cẩm Hùng')).toBeInTheDocument()
    expect(screen.getByText('A1')).toBeInTheDocument()
    expect(screen.getByText('Đã duyệt')).toBeInTheDocument()
    expect(screen.getByText('Mặc định')).toBeInTheDocument()
    expect(screen.getByText('1 Bao = 25 Kg')).toBeInTheDocument()
    expect(screen.getByText('NL1 đóng bao 25 kg')).toBeInTheDocument()
  })

  it('bỏ mục trống: không mặc định, không tên hàng, không mã bên họ', () => {
    renderCard(<SupplierCodeCard pair={pair({ is_default: false, supplier_item_name: '', supplier_item_code: '' })} />)
    expect(screen.queryByText('Mặc định')).toBeNull()
    expect(screen.queryByText('Tên hàng bên họ')).toBeNull()
  })

  it('đặt nút thao tác ở đầu thẻ và tick được dòng', () => {
    const onToggle = vi.fn()
    renderCard(<SupplierCodeCard pair={pair()} checked={false} onToggle={onToggle} actions={<button type="button">Menu</button>} />)
    expect(screen.getByRole('button', { name: 'Menu' })).toBeInTheDocument()
    fireEvent.click(screen.getByRole('checkbox'))
    expect(onToggle).toHaveBeenCalled()
  })

  it('màn Duyệt hiện liên kết mã của mình thay cho trạng thái', () => {
    renderCard(<SupplierCodeCard pair={pair()} showProduct />)
    expect(screen.getByRole('link')).toHaveTextContent('NL1 Nguyên liệu 1')
    expect(screen.queryByText('Đã duyệt')).toBeNull()
  })
})
