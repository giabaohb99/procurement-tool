import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as Api from '@/core/api'

import { SiteKeepersField } from './site-keepers-field'

const apiGet = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', async (importOriginal) => ({
  ...(await importOriginal<typeof Api>()),
  apiGet: (...args: unknown[]) => apiGet(...args),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
  }),
}))

function renderField() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <SiteKeepersField site={{ id: 10, code: 'DEGOCT', name: 'Dego Cần Thơ' }} />
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  granted = new Set(['role.read'])
  apiGet.mockReset().mockResolvedValue([
    {
      id: 5,
      warehouse_id: 10,
      warehouse_name: 'Dego Cần Thơ',
      user_id: 7,
      user_name: 'Thủ kho Giả',
      company_id: null,
      company_name: 'Mọi công ty',
      note: '',
    },
    {
      id: 6,
      warehouse_id: 12,
      warehouse_name: 'Chờ kiểm',
      user_id: 8,
      user_name: 'Thủ kho Cũ',
      company_id: 1,
      company_name: 'Công ty A',
      note: '',
    },
  ])
})

describe('SiteKeepersField', () => {
  it('marks only the old row that still sits on a sub-warehouse', async () => {
    renderField()
    const list = await screen.findByRole('list', { name: 'Thủ kho của kho này' })
    expect(list).toHaveTextContent('Thủ kho Cũ · Công ty A · đang gán ở kho con Chờ kiểm')
    expect(screen.getAllByText(/đang gán ở kho con/)).toHaveLength(1)
    expect(apiGet).toHaveBeenCalledWith('/api/stock/sites/10/keepers')
  })

  it('offers Gán thủ kho only with role.write', async () => {
    renderField()
    await screen.findByText('Thủ kho Cũ')
    expect(screen.queryByRole('button', { name: 'Gán thủ kho' })).not.toBeInTheDocument()
  })
})
