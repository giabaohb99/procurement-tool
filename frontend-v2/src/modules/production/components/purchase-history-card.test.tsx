import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import { PurchaseHistoryCard } from './purchase-history-card'

const base = {
  id: 1, po_id: 7, po_code: 'PO00424', source: '', product_code: 'NL1', product_name: 'Nguyên liệu 1', supplier_code: 'NCC1',
  supplier_name: 'Cầm Hùng', company_id: 1, company_name: 'DEGO Holding', order_date: '2026-11-05', unit: 'Kg', qty_order: 1500,
  price: 12000, vat: 8, amount: 19440000, completed_at: '', extra: {},
} as unknown as PurchaseHistoryRow

const renderCard = (row: PurchaseHistoryRow, props: { byProduct?: boolean; showPartner?: boolean } = {}) =>
  render(<MemoryRouter><PurchaseHistoryCard row={row} byProduct={props.byProduct ?? true} showPartner={props.showPartner ?? true} /></MemoryRouter>)

describe('PurchaseHistoryCard', () => {
  it('hiện mã PO là liên kết, ngày, nhà cung cấp, số lượng, VAT và công ty', () => {
    renderCard(base)
    expect(screen.getByRole('link', { name: 'PO00424' })).toHaveAttribute('href', expect.stringContaining('7'))
    expect(screen.getByText('05/11/2026')).toBeInTheDocument()
    expect(screen.getByText('Cầm Hùng')).toBeInTheDocument()
    expect(screen.getByText('1.500 Kg')).toBeInTheDocument()
    expect(screen.getByText('8%')).toBeInTheDocument()
    expect(screen.getByText('DEGO Holding')).toBeInTheDocument()
  })

  it('shows the received quantity the amount is based on, and hides it for old Excel rows', () => {
    const { unmount } = renderCard({ ...base, extra: { qty_received: 1200 } } as PurchaseHistoryRow)
    expect(screen.getByText('1.200 Kg')).toBeInTheDocument()
    unmount()
    renderCard(base)
    expect(screen.queryByText('Số lượng nhận')).toBeNull()
  })

  it('shows the MISA code when the order has one and skips the line otherwise', () => {
    const { unmount } = renderCard({ ...base, misa_code: 'ĐMH12912' })
    expect(screen.getByText('ĐMH12912')).toBeInTheDocument()
    unmount()
    renderCard(base)
    expect(screen.queryByText('Mã MISA')).toBeNull()
  })

  it('thiếu quyền xem nhà cung cấp thì không lộ tên nhà cung cấp', () => {
    renderCard(base, { showPartner: false })
    expect(screen.queryByText('Cầm Hùng')).toBeNull()
  })

  it('tra theo nhà cung cấp thì đối tác là sản phẩm', () => {
    renderCard(base, { byProduct: false })
    expect(screen.getByText('Nguyên liệu 1')).toBeInTheDocument()
    expect(screen.queryByText('Cầm Hùng')).toBeNull()
  })

  it('dữ liệu cũ không có đơn thì hiện nhãn thay cho liên kết, thiếu công ty và ngày thì bỏ dòng', () => {
    renderCard({ ...base, po_id: 0, order_date: '', company_name: '' })
    expect(screen.getByText('Nhập từ Excel')).toBeInTheDocument()
    expect(screen.queryByRole('link')).toBeNull()
    expect(screen.queryByText('DEGO Holding')).toBeNull()
  })

  it('tên rất dài không làm vỡ thẻ', () => {
    const name = 'Công ty trách nhiệm hữu hạn thương mại và dịch vụ '.repeat(6)
    renderCard({ ...base, supplier_name: name })
    expect(screen.getByText(name.trim())).toHaveClass('break-words')
  })
})
