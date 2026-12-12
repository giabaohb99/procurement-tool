import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import { useUrlSort } from './use-url-sort'

/** Dựng hai bảng cùng một đường dẫn (bảng trang gốc không tiền tố, bảng trong tab có tiền tố) và đọc lại đường dẫn. */
function renderTwoTables(initial: string) {
  const wrapper = ({ children }: { children: ReactNode }) => <MemoryRouter initialEntries={[initial]}>{children}</MemoryRouter>
  return renderHook(
    () => ({ bare: useUrlSort(), tab: useUrlSort('stock.'), search: useLocation().search }),
    { wrapper },
  )
}

describe('useUrlSort prefix', () => {
  it('writes the prefixed pair when a tab table sorts and leaves the bare pair alone', () => {
    const { result } = renderTwoTables('/inventory/warehouses/33?tab=stock&sort_by=code&sort_dir=desc')
    act(() => result.current.tab.handleSortChange('qty', 'desc'))

    const params = new URLSearchParams(result.current.search)
    expect(params.get('stock.sort_by')).toBe('qty')
    expect(params.get('stock.sort_dir')).toBe('desc')
    expect(params.get('sort_by')).toBe('code')
    expect(params.get('sort_dir')).toBe('desc')
    expect(params.get('tab')).toBe('stock')
    expect(result.current.tab).toMatchObject({ sortBy: 'qty', sortDir: 'desc' })
    expect(result.current.bare).toMatchObject({ sortBy: 'code', sortDir: 'desc' })
  })

  it('writes the bare pair when the page table sorts and leaves the prefixed pair alone', () => {
    const { result } = renderTwoTables('/x?stock.sort_by=qty&stock.sort_dir=asc')
    act(() => result.current.bare.handleSortChange('name', 'asc'))

    const params = new URLSearchParams(result.current.search)
    expect(params.get('sort_by')).toBe('name')
    expect(params.get('stock.sort_by')).toBe('qty')
    expect(params.get('stock.sort_dir')).toBe('asc')
  })

  it('clearing the tab sort removes only its own pair', () => {
    const { result } = renderTwoTables('/x?sort_by=code&sort_dir=asc&stock.sort_by=qty&stock.sort_dir=desc')
    act(() => result.current.tab.handleSortChange('', 'asc'))

    const params = new URLSearchParams(result.current.search)
    expect(params.has('stock.sort_by')).toBe(false)
    expect(params.has('stock.sort_dir')).toBe(false)
    expect(params.get('sort_by')).toBe('code')
    expect(result.current.tab.sortBy).toBe('')
  })

  it('does not read the bare pair as the tab sort, nor the prefixed pair as the page sort', () => {
    const { result } = renderTwoTables('/x?sort_by=code&stock.sort_dir=desc')
    expect(result.current.tab).toMatchObject({ sortBy: '', sortDir: 'desc' })
    expect(result.current.bare).toMatchObject({ sortBy: 'code', sortDir: 'asc' })
  })
})
