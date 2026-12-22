import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { SupplierPayablesSummary } from './supplier-payables-summary'

const part = <T,>(data: T) => ({ data, isLoading: false, isError: false })
const debt = { total: 1000000, paid: 250000, remaining: 750000, overdue: 300000 }
const kpi = { key: 'A', trans: 10, late: 4, rate: 40, warn: true }

describe('SupplierPayablesSummary', () => {
  it('shows what is still owed, what is overdue, the paid share and the delivery rating', () => {
    render(<SupplierPayablesSummary debt={part(debt)} kpi={part(kpi)} contractCount={2} />)
    expect(screen.getByText('750.000 đ')).toBeInTheDocument()
    expect(screen.getByText('Quá hạn 300.000 đ')).toBeInTheDocument()
    expect(screen.getByText('Đã trả 250.000 đ')).toBeInTheDocument()
    expect(screen.getByText('Tổng nợ 1.000.000 đ')).toBeInTheDocument()
    expect(screen.getByText(/^4 lần \(40\s?%\)$/)).toBeInTheDocument()
    expect(screen.getByText('Tỷ lệ giao trễ cao (trên 30%)')).toBeInTheDocument()
  })

  it('says there is no debt or delivery instead of printing zeros and dashes', () => {
    render(<SupplierPayablesSummary debt={part({ total: 0, paid: 0, remaining: 0, overdue: 0 })} kpi={part(null)} contractCount={0} />)
    expect(screen.getByText('Chưa phát sinh công nợ.')).toBeInTheDocument()
    expect(screen.getByText('Chưa ghi nhận lần giao hàng nào.')).toBeInTheDocument()
    expect(screen.queryByText(/Quá hạn/)).toBeNull()
  })

  it('reports a failed load as a failure, never as zero debt', () => {
    const failed = { data: undefined, isLoading: false, isError: true }
    render(<SupplierPayablesSummary debt={failed} kpi={failed} />)
    expect(screen.getByText('Không tải được số công nợ.')).toBeInTheDocument()
    expect(screen.getByText('Không tải được đánh giá giao hàng.')).toBeInTheDocument()
  })

  it('omits the parts the viewer may not read, and the whole frame when nothing is left', () => {
    const { container, rerender } = render(<SupplierPayablesSummary debt={part(debt)} />)
    expect(screen.queryByText(/Đánh giá giao hàng/)).toBeNull()
    rerender(<SupplierPayablesSummary />)
    expect(container).toBeEmptyDOMElement()
  })
})
