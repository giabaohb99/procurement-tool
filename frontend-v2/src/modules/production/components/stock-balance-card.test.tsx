import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { StockBalanceCard, type StockRow } from './stock-balance-card'

const row = (patch: Record<string, unknown> = {}) =>
  ({
    id: 1, warehouse_name: 'Bao bì', brand_name: 'Cầm Hùng', condition: 1, condition_label: 'Dùng được', lot_no: 'L-09',
    qty: '1500.5', unit_name: 'Kg', value: '3000000', can_see_value: true, ...patch,
  }) as unknown as StockRow

describe('StockBalanceCard', () => {
  it('hiện kho, thương hiệu, tình trạng, lô, số lượng kèm đơn vị và giá trị', () => {
    render(<StockBalanceCard row={row()} showValue />)
    expect(screen.getByText('Bao bì')).toBeInTheDocument()
    expect(screen.getByText('Cầm Hùng')).toBeInTheDocument()
    expect(screen.getByText('Dùng được')).toBeInTheDocument()
    expect(screen.getByText('L-09')).toBeInTheDocument()
    expect(screen.getByText(/Kg$/)).toBeInTheDocument()
    expect(screen.getByText('Giá trị (VNĐ)')).toBeInTheDocument()
  })

  it('không có lô thì bỏ ô Lô', () => {
    render(<StockBalanceCard row={row({ lot_no: '' })} showValue />)
    expect(screen.queryByText('Lô')).toBeNull()
  })

  it('còn hàng mà giá trị 0 thì ghi Chưa có giá, không hiện số 0', () => {
    render(<StockBalanceCard row={row({ value: '0' })} showValue />)
    expect(screen.getByText('Chưa có giá')).toBeInTheDocument()
  })

  it('người xem không có quyền giá trị thì không có ô giá trị', () => {
    render(<StockBalanceCard row={row()} showValue={false} />)
    expect(screen.queryByText('Giá trị (VNĐ)')).toBeNull()
    render(<StockBalanceCard row={row({ can_see_value: false })} showValue />)
    expect(screen.queryAllByText('Giá trị (VNĐ)')).toHaveLength(0)
  })
})
