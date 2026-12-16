import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type { BomWhereUsedItem } from '../types/bom-where-used'
import { BomWhereUsedCard } from './bom-where-used-card'

const row: BomWhereUsedItem = {
  bom_id: 7, bom_code: 'BDM_TP1_02', product_id: 3, product_code: 'TP1', product_name: 'Thành phẩm 1', version_no: 2, status: 3, status_label: 'Hiệu lực',
  is_default: true, processor_id: 5, processor_name: 'Nơi gia công A', purpose: 1, line_id: 9, line_no: 1, line_role: 1, line_role_label: 'Vật tư chính',
  qty: '0.250000', qty_basis: 2, unit_id: 2, unit_name: 'Kg', supplied_by: 3,
}

const renderCard = (canPush = true, onPush = vi.fn()) =>
  render(<MemoryRouter><BomWhereUsedCard row={row} canPush={canPush} onPush={onPush} /></MemoryRouter>)

describe('BomWhereUsedCard', () => {
  it('shows quantity with unit, place, basis and supplier in plain words', () => {
    renderCard()
    expect(screen.getByText('0,25 Kg')).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công A')).toBeInTheDocument()
    expect(screen.getByText('Theo một thùng')).toBeInTheDocument()
    expect(screen.getByText('Nơi gia công')).toBeInTheDocument()
  })

  it('links to the bom page and never nests a button inside a button', () => {
    const { container } = renderCard()
    expect(screen.getByRole('link', { name: /BDM_TP1_02/ })).toHaveAttribute('href', '/production/boms/7')
    expect(container.querySelector('button button')).toBeNull()
  })

  it('"Tra tiếp" calls back once and is disabled when the code is already in the trail', () => {
    const onPush = vi.fn()
    const { unmount } = renderCard(true, onPush)
    fireEvent.click(screen.getByRole('button', { name: /Tra tiếp/ }))
    expect(onPush).toHaveBeenCalledTimes(1)
    unmount()
    renderCard(false)
    expect(screen.getByRole('button', { name: /Tra tiếp/ })).toBeDisabled()
  })
})
