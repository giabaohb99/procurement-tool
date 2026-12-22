import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { SUPPLIER_CRUD_CONFIG } from '../config/supplier-crud'
import type { Supplier } from '../types/supplier'
import { SupplierListCard } from './supplier-list-card'

const supplier = (patch: Partial<Supplier> = {}): Supplier => ({
  id: 1,
  code: 'MEKONG',
  name: 'CÔNG TY TNHH NGUYÊN LIỆU NÔNG NGHIỆP MEKONG',
  legal_type: 'company',
  legal_type_label: 'Công ty',
  tax_code: '1800123456',
  address: '12 Trần Hưng Đạo, Cần Thơ',
  supplier_type: 'goods',
  contact_person: 'Chị Lan',
  phone: '0909000111',
  payment_terms: 'Công nợ 30 ngày',
  inspection_days: 0,
  return_days: 0,
  invoice_deadline: '',
  bank_account: '',
  bank_name: '',
  bank_account_name: '',
  vat: 0.08,
  is_active: true,
  updated_at: '2026-12-20T08:00:00',
  ...patch,
})

describe('SupplierListCard', () => {
  it('is wired as the mobile card of the supplier list, with the compact toolbar and sort', () => {
    expect(SUPPLIER_CRUD_CONFIG.mobileCard).toBeTypeOf('function')
    expect(SUPPLIER_CRUD_CONFIG.mobileToolbar).toBe(true)
    expect(SUPPLIER_CRUD_CONFIG.mobileSort).toBe(true)
  })

  it('shows code, legal name, one terms line and one contact line; VAT is read as a ratio (0.08 is 8%, not 0.08%)', () => {
    render(<SupplierListCard supplier={supplier()} />)
    expect(screen.getByText('MEKONG')).toBeInTheDocument()
    expect(screen.getByText('CÔNG TY TNHH NGUYÊN LIỆU NÔNG NGHIỆP MEKONG')).toBeInTheDocument()
    expect(screen.getByText(/^VAT 8\s?% · Công nợ 30 ngày · MST 1800123456$/)).toBeInTheDocument()
    expect(screen.getByText('Chị Lan · 0909000111')).toBeInTheDocument()
    expect(screen.getByText('12 Trần Hưng Đạo, Cần Thơ')).toBeInTheDocument()
  })

  //  Anh Được 22/12/2026: bản đầu gắn "Đang giao dịch" và "Nhà cung cấp hàng hóa" lên mọi thẻ, thành nhiễu.
  it('does not tag the common case (active goods supplier), only the special ones', () => {
    const { unmount } = render(<SupplierListCard supplier={supplier()} />)
    expect(screen.queryByText('Đang giao dịch')).not.toBeInTheDocument()
    expect(screen.queryByText(/Nhà cung cấp hàng hóa/)).not.toBeInTheDocument()
    unmount()
    render(<SupplierListCard supplier={supplier({ is_processor: true, is_internal: true, is_active: false, supplier_type: 'transport' })} />)
    expect(screen.getByText('Nơi gia công')).toBeInTheDocument()
    expect(screen.getByText('Vận chuyển')).toBeInTheDocument()
    expect(screen.getByText('Nhà máy nội bộ')).toBeInTheDocument()
    expect(screen.getByText('Ngừng giao dịch')).toBeInTheDocument()
  })

  it('drops empty lines instead of printing blanks or dashes; VAT 0 still shows (goods without tax)', () => {
    render(
      <SupplierListCard
        supplier={supplier({ tax_code: '', contact_person: ' ', phone: '', payment_terms: '', address: '   ', vat: 0 })}
      />,
    )
    expect(screen.getByText(/^VAT 0\s?%$/)).toBeInTheDocument()
    expect(screen.queryByText(/MST/)).not.toBeInTheDocument()
    expect(screen.queryByText(/·/)).not.toBeInTheDocument()
  })

  it('never renders a link inside the card (the whole card is a button)', () => {
    const { container } = render(<SupplierListCard supplier={supplier()} />)
    expect(container.querySelector('a')).toBeNull()
  })
})
