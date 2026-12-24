import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudDetailPage } from '@/shared/crud'
import { ITEM_GROUP_CRUD_CONFIG } from './item-group-crud'

const api = vi.hoisted(() => ({ get: vi.fn(), patch: vi.fn() }))
//  Thẻ ô thuộc tính gọi đường API riêng và có bài kiểm riêng (duoc-CR-886).
vi.mock('../components/item-group-attribute-card', () => ({ ItemGroupAttributeCard: () => null }))
vi.mock('@/core/api', async (orig) => ({
  ...(await orig<object>()),
  apiGet: (...a: unknown[]) => api.get(...a),
  apiPatch: (...a: unknown[]) => api.patch(...a),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))

const row = { id: 36, code: 'PL036', name: 'Chai Nhôm', std_days: '33', std_days_unavail: '33', apply_date: '01/03/2026', note: '', is_active: true }

describe('item group detail form', () => {
  beforeEach(() => {
    api.patch.mockReset().mockResolvedValue(row)
    api.get.mockReset().mockImplementation(async (url: string) =>
      url === '/api/item-groups/36' ? row : url.includes('audit') ? [] : { total: 0, items: [] })
  })

  it('shows the stored date, drops the locked boxes, and saves switch and date in the stored shape', async () => {
    render(
      <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
        <MemoryRouter initialEntries={['/g/36']}>
          <Routes><Route path="/g/:id" element={<CrudDetailPage config={ITEM_GROUP_CRUD_CONFIG} />} /></Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
    expect(await screen.findByRole('heading', { name: 'Chai Nhôm' })).toBeInTheDocument()
    await waitFor(() => expect(screen.getByLabelText('Ngày áp dụng')).toHaveTextContent('01/03/2026'))
    expect(screen.queryByText('Mã phân loại')).toBeNull()
    fireEvent.click(screen.getByRole('switch', { name: 'Đang dùng' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(api.patch).toHaveBeenCalled())
    expect(api.patch.mock.calls[0][1]).toMatchObject({ is_active: false, apply_date: '01/03/2026', std_days: '33' })
  })
})
