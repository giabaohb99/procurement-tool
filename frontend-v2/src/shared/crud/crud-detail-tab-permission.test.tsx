import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudDetailPage } from './crud-detail-page'
import type { CrudConfig, CrudRecord } from './types'

const state = vi.hoisted(() => ({ perms: new Set<string>() }))

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(async () => ({ id: 5, code: 'A', name: 'Mã thử' })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => state.perms.has(`${entity}.${action}`),
    canAny: () => true,
  }),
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

//  duoc-CR-813: tab khai `permission` chỉ hiện với người có quyền; link sâu vào tab ẩn rơi về Thông tin.
const CONFIG: CrudConfig<Row> = {
  entity: 'product',
  title: 'Sản phẩm',
  unitLabel: 'sản phẩm',
  apiPath: '/api/products',
  storageKey: 'test.tab-perm',
  columns: [],
  listRoute: '/p',
  detailRoute: (id) => `/p/${id}`,
  formFields: [{ name: 'name', label: 'Tên' }],
  tabs: [
    { key: 'free', label: 'Tab tự do', render: () => <div>noi dung tu do</div> },
    {
      key: 'stock',
      label: 'Tồn kho',
      permission: { entity: 'stock', action: 'read' },
      render: () => <div>noi dung ton</div>,
    },
  ],
}

function renderPage(url = '/p/5') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[url]}>
        <Routes>
          <Route path="/p/:id" element={<CrudDetailPage config={CONFIG} />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('CrudDetailPage tab permission', () => {
  beforeEach(() => {
    state.perms = new Set(['product.read', 'product.write'])
  })

  it('hides a tab whose permission the user lacks and keeps the free ones', async () => {
    renderPage()
    expect(await screen.findByRole('tab', { name: 'Tab tự do' })).toBeInTheDocument()
    expect(screen.queryByRole('tab', { name: 'Tồn kho' })).not.toBeInTheDocument()
  })

  it('shows the tab for a user who has the permission', async () => {
    state.perms.add('stock.read')
    renderPage()
    expect(await screen.findByRole('tab', { name: 'Tồn kho' })).toBeInTheDocument()
  })

  it('falls back to the info tab for a deep link into a hidden tab', async () => {
    renderPage('/p/5?tab=stock')
    expect(await screen.findByRole('tab', { name: 'Tab tự do' })).toBeInTheDocument()
    expect(screen.queryByText('noi dung ton')).not.toBeInTheDocument()
  })
})
