import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiGet } from '@/core/api'
import { CrudListPage } from './crud-list-page'
import type { CrudConfig, CrudRecord } from './types'

const state = vi.hoisted(() => ({ perms: new Set<string>() }))

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(async () => ({ items: [], total: 0, page: 1, page_size: 20 })),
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

interface Row extends CrudRecord {
  id: number
  name: string
}

//  bao-CR-818 (rà cụm 2, N4): ô lọc nhanh nạp danh mục KHÁC phải xét quyền đọc danh mục đó.
const CONFIG: CrudConfig<Row> = {
  entity: 'contract',
  title: 'Hợp đồng',
  unitLabel: 'hợp đồng',
  apiPath: '/api/contracts',
  storageKey: 'test.qf-perm',
  columns: [{ key: 'name', header: 'Tên', cell: (r) => r.name }],
  listRoute: '/c',
  detailRoute: (id) => `/c/${id}`,
  formFields: [{ name: 'name', label: 'Tên' }],
  quickFilters: [
    {
      key: 'company_id',
      label: 'Công ty ký',
      type: 'select',
      sourceUrl: '/api/companies',
      permission: { entity: 'company', action: 'read' },
    },
    { key: 'expiry', label: 'Tình trạng hạn', type: 'select', options: [{ value: 'expired', label: 'Hết hạn' }] },
  ],
}

function renderPage(url: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[url]}>
        <CrudListPage config={CONFIG} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

function listCalls() {
  return vi.mocked(apiGet).mock.calls.filter(([path]) => path === '/api/contracts')
}

describe('CrudListPage — ô lọc nhanh có khai quyền', () => {
  beforeEach(() => {
    state.perms = new Set(['contract.read'])
    vi.mocked(apiGet).mockClear()
  })

  it('thiếu company.read: không dựng ô Công ty ký, không gọi /api/companies, bỏ company_id khỏi tham số', async () => {
    renderPage('/c?company_id=7&expiry=expired')
    await waitFor(() => expect(listCalls().length).toBeGreaterThan(0))
    expect(screen.queryAllByLabelText('Công ty ký')).toHaveLength(0)
    expect(screen.getAllByLabelText('Tình trạng hạn').length).toBeGreaterThan(0)
    expect(vi.mocked(apiGet).mock.calls.some(([path]) => path === '/api/companies')).toBe(false)
    const params = (listCalls().at(-1)?.[1] as { params: Record<string, unknown> }).params
    expect(params.company_id).toBeUndefined()
    expect(params.expiry).toBe('expired')
  })

  it('có company.read: ô hiện và tham số đi theo URL', async () => {
    state.perms.add('company.read')
    renderPage('/c?company_id=7')
    await waitFor(() => expect(listCalls().length).toBeGreaterThan(0))
    expect(screen.getAllByLabelText('Công ty ký').length).toBeGreaterThan(0)
    const params = (listCalls().at(-1)?.[1] as { params: Record<string, unknown> }).params
    expect(params.company_id).toBe('7')
  })
})
