import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import { StockKpiTiles } from './stock-kpi-tiles'

describe('StockKpiTiles (bao-CR-810 rút gọn kho con, khung 1)', () => {
  it('makes a tile with a click handler a toggle button, keeps the others as plain boxes', async () => {
    const onClick = vi.fn()
    render(
      <StockKpiTiles
        tiles={[
          { id: 'bin-defect', value: '6 mã', label: 'Lỗi', hint: 'Bấm để xem riêng hàng lỗi', onClick, active: true },
          { id: 'short', value: '2', label: 'Mã dưới mức' },
        ]}
      />,
    )
    const tile = screen.getByRole('button', { name: /6 mã\s*Lỗi\s*Bấm để xem riêng hàng lỗi/ })
    expect(tile).toHaveAttribute('aria-pressed', 'true')
    expect(tile).toHaveAttribute('type', 'button')
    await userEvent.click(tile)
    expect(onClick).toHaveBeenCalledTimes(1)
    expect(screen.getAllByRole('button')).toHaveLength(1)
    expect(screen.getByText('Mã dưới mức')).toBeInTheDocument()
  })

  it('reports an unselected clickable tile as not pressed', () => {
    render(<StockKpiTiles tiles={[{ id: 'bin-usable', value: '412 mã', label: 'Dùng được', onClick: vi.fn() }]} />)
    expect(screen.getByRole('button', { name: /Dùng được/ })).toHaveAttribute('aria-pressed', 'false')
  })

  it('hides the numbers while loading but keeps the labels', () => {
    render(<StockKpiTiles loading tiles={[{ id: 'bin-scrap', value: '9 mã', label: 'Chờ hủy', onClick: vi.fn() }]} />)
    expect(screen.queryByText('9 mã')).not.toBeInTheDocument()
    expect(screen.getByText('Chờ hủy')).toBeInTheDocument()
  })
})
