import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { SupplierCodeApprovalPage } from './supplier-code-approval-page'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  enabled: [] as Array<boolean | undefined>,
  params: [] as Array<Record<string, unknown>>,
  list: { items: [] as unknown[], total: 0 },
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-product-supplier-codes', () => ({
  useProductSupplierCodes: (params: Record<string, unknown>, opts: { enabled?: boolean }) => {
    state.params.push(params)
    state.enabled.push(opts.enabled)
    return { data: state.list, isLoading: false, isError: false, refetch: vi.fn() }
  },
  useSupplierCodeMutations: () => ({ approve: { isPending: false, mutateAsync: vi.fn() } }),
}))
vi.mock('../hooks/use-supplier-code-options', () => ({ useSupplierCodeOptions: () => ({ supplierOptions: [], unitOptions: [] }) }))

const renderPage = (url = '/production/supplier-codes/pending') =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[url]}>
        <SupplierCodeApprovalPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )

describe('SupplierCodeApprovalPage', () => {
  beforeEach(() => {
    state.perms = new Set(['product.approve', 'supplier.read'])
    state.enabled = []
    state.params = []
    state.list = { items: [], total: 0 }
  })

  it('có product.approve mà thiếu cả hai khóa đọc: báo thiếu quyền, không gọi API danh sách', () => {
    state.perms = new Set(['product.approve'])
    renderPage()
    expect(screen.getByText('Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp.')).toBeInTheDocument()
    expect(state.enabled.every((e) => e === false)).toBe(true)
  })

  it('gọi danh sách với status chờ duyệt cố định', () => {
    renderPage()
    expect(state.params.at(-1)).toMatchObject({ status: [1], page: 1 })
  })

  it('rỗng không lọc khác rỗng vì bộ lọc', () => {
    renderPage()
    expect(screen.getByText('Không có cặp mã nào chờ duyệt.')).toBeInTheDocument()
  })

  it('rỗng vì bộ lọc đọc từ đường dẫn: câu riêng', () => {
    renderPage('/production/supplier-codes/pending?q=abc')
    expect(screen.getByText('Không có cặp chờ duyệt khớp bộ lọc.')).toBeInTheDocument()
    expect(state.params.at(-1)).toMatchObject({ q: 'abc' })
  })
})
