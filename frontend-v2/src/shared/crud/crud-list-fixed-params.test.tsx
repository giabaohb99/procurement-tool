import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiGet } from '@/core/api'
import { CrudListPage } from './crud-list-page'
import type { CrudConfig, CrudRecord } from './types'

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(async () => ({ items: [], total: 0, page: 1, page_size: 20 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

interface Row extends CrudRecord {
  id: number
  name: string
}

/** duoc-CR-824: `fixedListParams` luôn gửi kèm lượt gọi danh sách; lọc nhanh thay được; không khai thì y như cũ. */
const BASE: CrudConfig<Row> = {
  entity: 'product',
  title: 'Mã',
  unitLabel: 'mã',
  apiPath: '/api/things',
  storageKey: 'test.fixed-params',
  columns: [{ key: 'name', header: 'Tên', cell: (r) => r.name }],
  listRoute: '/t',
  detailRoute: (id) => `/t/${id}`,
  formFields: [{ name: 'name', label: 'Tên' }],
  quickFilters: [
    { key: 'item_role', label: 'Loại mã', type: 'select', options: [{ value: '4', label: 'Thành phẩm' }] },
  ],
  filterConfig: { fields: [
      { name: 'code', label: 'Mã', type: 'text' },
      { name: 'name', label: 'Tên', type: 'text' },
    ], allowConjunctionToggle: true },
}

function renderPage(config: CrudConfig<Row>, url: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[url]}>
        <CrudListPage config={config} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

function lastParams() {
  const calls = vi.mocked(apiGet).mock.calls.filter(([path]) => path === '/api/things')
  return (calls.at(-1)?.[1] as { params: Record<string, unknown> }).params
}

describe('CrudListPage — fixedListParams', () => {
  beforeEach(() => vi.mocked(apiGet).mockClear())

  it('có khai thì tham số có trong lượt gọi danh sách', async () => {
    renderPage({ ...BASE, fixedListParams: { item_role: '0,1,2,3,4,5' } }, '/t')
    await waitFor(() => expect(vi.mocked(apiGet)).toHaveBeenCalled())
    expect(lastParams().item_role).toBe('0,1,2,3,4,5')
  })

  it('lọc nhanh cùng khóa thì giá trị người dùng thay giá trị cố định', async () => {
    renderPage({ ...BASE, fixedListParams: { item_role: '0,1,2,3,4,5' } }, '/t?item_role=4')
    await waitFor(() => expect(vi.mocked(apiGet)).toHaveBeenCalled())
    expect(lastParams().item_role).toBe('4')
  })

  it('bộ lọc nâng cao hoặc: khóa cố định vẫn là khóa trần, không đi cùng toán tử nào', async () => {
    renderPage({ ...BASE, fixedListParams: { item_role: '0,1,2,3,4,5' } }, '/t?code__contains=SP0&name__contains=X&conjunction=or')
    await waitFor(() => expect(vi.mocked(apiGet)).toHaveBeenCalled())
    const params = lastParams()
    expect(params.item_role).toBe('0,1,2,3,4,5')
    expect(Object.keys(params).filter((k) => k.startsWith('item_role'))).toEqual(['item_role'])
    expect(params.conjunction).toBe('or')
  })

  it('không khai thì lượt gọi y như cũ (không có tham số lạ)', async () => {
    renderPage(BASE, '/t')
    await waitFor(() => expect(vi.mocked(apiGet)).toHaveBeenCalled())
    expect(lastParams()).not.toHaveProperty('item_role')
  })
})

/** duoc-CR-824 (đợt 3b): nút Xuất Excel nhận đúng bộ tham số của danh sách, bỏ phân trang. */
describe('CrudListPage: renderToolbarExtra nhận listParams', () => {
  beforeEach(() => vi.mocked(apiGet).mockClear())

  it('listParams có tham số cố định, ô lọc nhanh, thứ tự; không có page, page_size', async () => {
    const seen: Array<Record<string, unknown>> = []
    renderPage(
      {
        ...BASE,
        fixedListParams: { item_role: '0,1,2,3,4,5', include: 'bom,legal' },
        renderToolbarExtra: (ctx) => {
          seen.push(ctx.listParams)
          return <span>nút xuất</span>
        },
      },
      '/t?item_role=4&sort_by=name&sort_dir=desc',
    )
    expect(await screen.findByText('nút xuất')).toBeInTheDocument()
    const last = seen.at(-1) ?? {}
    expect(last).toMatchObject({ item_role: '4', include: 'bom,legal', sort_by: 'name', sort_dir: 'desc' })
    expect('page' in last).toBe(false)
    expect('page_size' in last).toBe(false)
  })
})
