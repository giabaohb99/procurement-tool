import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { CardField, CardFields } from './product-card-fields'

describe('CardField', () => {
  it('hiện nhãn và giá trị', () => {
    render(<CardFields><CardField label="Lô">L-01</CardField></CardFields>)
    expect(screen.getByText('Lô')).toBeInTheDocument()
    expect(screen.getByText('L-01')).toBeInTheDocument()
  })

  it('bỏ cả ô khi giá trị trống', () => {
    render(
      <CardFields>
        <CardField label="Lô">{''}</CardField>
        <CardField label="Ghi chú">{null}</CardField>
        <CardField label="Kho">{false}</CardField>
      </CardFields>,
    )
    expect(screen.queryByText('Lô')).toBeNull()
    expect(screen.queryByText('Ghi chú')).toBeNull()
    expect(screen.queryByText('Kho')).toBeNull()
  })

  it('giữ số 0 là giá trị thật', () => {
    render(<CardFields><CardField label="VAT">{0}</CardField></CardFields>)
    expect(screen.getByText('0')).toBeInTheDocument()
  })

  it('ô dài chiếm cả hàng', () => {
    render(<CardFields><CardField label="Tên" wide>Rất dài</CardField></CardFields>)
    expect(screen.getByText('Tên').parentElement).toHaveClass('col-span-2')
  })
})
