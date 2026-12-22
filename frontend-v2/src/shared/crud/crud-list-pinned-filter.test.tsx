import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudListPage } from './crud-list-page'
import type { CrudConfig } from './types'

const api = vi.hoisted(() => ({ get: vi.fn() }))
vi.mock('@/core/api', async (orig) => ({ ...(await orig<object>()), apiGet: (...a: unknown[]) => api.get(...a) }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))

type Row = { id: number; name: string }
const config: CrudConfig<Row> = {
  entity: 'unit', title: 'Đơn vị', unitLabel: 'đơn vị', apiPath: '/api/units', storageKey: 'test.pinned',
  columns: [{ key: 'name', header: 'Tên', cell: (r) => r.name }],
  formFields: [],
  mobileCard: (r) => r.name,
  mobileToolbar: true,
  filterConfig: { fields: [{ name: 'name', label: 'Tên', type: 'text' }] },
  quickFilters: [
    { key: 'category', label: 'Nhóm', type: 'select', mobilePinned: true, options: [{ value: '2', label: 'Khối lượng' }, { value: '6', label: 'Đóng gói' }] },
    { key: 'is_active', label: 'Trạng thái', type: 'select', options: [{ value: 'true', label: 'Đang dùng' }] },
    { key: 'kind', label: 'Kiểu', type: 'select', options: [{ value: '1', label: 'Một' }] },
  ],
}

function Where() {
  return <span data-testid="where">{useLocation().search}</span>
}
const renderAt = (search: string) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[`/u${search}`]}><CrudListPage config={config} /><Where /></MemoryRouter>
    </QueryClientProvider>,
  )

describe('CrudListPage pinned quick filter on a phone', () => {
  const original = window.matchMedia
  beforeEach(() => {
    api.get.mockReset().mockResolvedValue({ total: 1, items: [{ id: 1, name: 'Kg' }] })
    window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: () => {}, removeEventListener: () => {} })) as unknown as typeof window.matchMedia
  })
  afterEach(() => { window.matchMedia = original })

  it('shows the pinned filter as a select outside the sheet, without repeating it as a chip', async () => {
    renderAt('?category=2')
    expect(await screen.findByRole('combobox', { name: 'Nhóm' })).toHaveTextContent('Khối lượng')
    expect(screen.queryByRole('combobox', { name: 'Trạng thái' })).toBeNull()
    expect(screen.queryByRole('button', { name: /Bỏ lọc Nhóm/ })).toBeNull()
  })

  //  Trước duoc-CR-867 mỗi ô lọc tự ghi URL từ cùng một bản cũ nên lần sau đè lần trước: Xóa lọc còn sót bộ lọc.
  it('Xóa lọc removes every filter at once and keeps the search text and the order', async () => {
    renderAt('?q=ab&category=2&is_active=true&kind=1&sort_by=name&sort_dir=asc&name__contains=k')
    fireEvent.click(await screen.findByRole('button', { name: 'Xóa lọc' }))
    await waitFor(() => expect(screen.getByTestId('where').textContent).not.toContain('is_active'))
    const left = new URLSearchParams(screen.getByTestId('where').textContent ?? '')
    expect(Object.fromEntries(left)).toEqual({ q: 'ab', sort_by: 'name', sort_dir: 'asc' })
  })
})
