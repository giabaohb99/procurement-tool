import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { CrudMobileFilterChips } from './crud-mobile-filter-chips'
import type { QuickFilterConfig } from './types'

vi.mock('@/core/api', () => ({ apiGet: vi.fn().mockResolvedValue({ items: [{ id: 5, name: 'Dego Care' }] }) }))

const quickFilters: QuickFilterConfig[] = [
  { key: 'item_role', label: 'Loại mã', type: 'select', options: [{ value: '2', label: 'Nguyên liệu' }] },
  { key: 'brand_id', label: 'Thương hiệu', type: 'select', sourceUrl: '/api/product-brands' },
]

function renderChips(values: Record<string, string>, handlers = { onClearQuick: vi.fn(), onClearAll: vi.fn() }) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <CrudMobileFilterChips
        quickFilters={quickFilters}
        getQuickValue={(k) => values[k] ?? ''}
        {...handlers}
      />
    </QueryClientProvider>,
  )
  return handlers
}

describe('CrudMobileFilterChips', () => {
  it('renders nothing when no filter is active, including the "all" sentinel and empty strings', () => {
    renderChips({ item_role: 'all', brand_id: '' })
    expect(screen.queryByRole('group', { name: 'Bộ lọc đang bật' })).not.toBeInTheDocument()
  })

  it('shows one chip per active filter with the option label, and clears only that one', async () => {
    const { onClearQuick } = renderChips({ item_role: '2', brand_id: '5' })
    expect(screen.getByText('Loại mã: Nguyên liệu')).toBeInTheDocument()
    expect(await screen.findByText('Thương hiệu: Dego Care')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ lọc Loại mã: Nguyên liệu' }))
    expect(onClearQuick).toHaveBeenCalledWith('item_role')
    expect(onClearQuick).toHaveBeenCalledTimes(1)
  })

  it('falls back to the raw value when the remote catalog does not know it, and Xóa lọc clears everything', () => {
    const { onClearAll } = renderChips({ brand_id: '999' })
    expect(screen.getByText('Thương hiệu: 999')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Xóa lọc' }))
    expect(onClearAll).toHaveBeenCalledTimes(1)
  })
})
