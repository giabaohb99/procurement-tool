import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import { CrudDetailPage } from './crud-detail-page'
import type { CrudConfig, CrudRecord } from './types'

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(async () => ({ id: 5, code: 'A', name: 'Mã thử' })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))
vi.mock('@/shared/audit', () => ({
  AuditTimeline: () => <div>dấu vết</div>,
  AuditActivityFeed: () => <div>hoạt động</div>,
}))

interface Row extends CrudRecord {
  id: number
  code: string
  name: string
}

const prefetch = vi.fn()

//  duoc-CR-823: tab khai `prefetch` được nạp trước khi rê / dừng bàn phím trên tiêu đề; tab không khai thì không gọi gì.
const CONFIG: CrudConfig<Row> = {
  entity: 'product',
  title: 'Sản phẩm',
  unitLabel: 'sản phẩm',
  apiPath: '/api/products',
  storageKey: 'test.tab-prefetch',
  columns: [],
  listRoute: '/p',
  detailRoute: (id) => `/p/${id}`,
  formFields: [{ name: 'name', label: 'Tên' }],
  tabs: [
    { key: 'plain', label: 'Tab thường', render: () => <div>a</div> },
    { key: 'bom', label: 'Tab nạp trước', prefetch, render: () => <div>b</div> },
  ],
}

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={['/p/5']}>
        <Routes>
          <Route path="/p/:id" element={<CrudDetailPage config={CONFIG} />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return client
}

describe('CrudDetailPage nạp trước tab', () => {
  it('rê chuột lên tab có prefetch thì gọi với bản ghi và queryClient; tab thường không gọi', async () => {
    prefetch.mockClear()
    const client = renderPage()
    const plain = await screen.findByRole('tab', { name: 'Tab thường' })
    const tab = await screen.findByRole('tab', { name: 'Tab nạp trước' })
    fireEvent.pointerEnter(plain)
    expect(prefetch).not.toHaveBeenCalled()
    fireEvent.pointerEnter(tab)
    expect(prefetch).toHaveBeenCalledTimes(1)
    expect(prefetch.mock.calls[0][0]).toMatchObject({ id: 5, code: 'A' })
    expect(prefetch.mock.calls[0][1]).toBe(client)
  })

  it('bàn phím dừng trên tab cũng nạp trước', async () => {
    prefetch.mockClear()
    renderPage()
    fireEvent.focus(await screen.findByRole('tab', { name: 'Tab nạp trước' }))
    expect(prefetch).toHaveBeenCalledTimes(1)
  })
})
