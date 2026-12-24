import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudDetailPage } from './crud-detail-page'
import type { CrudConfig, CrudRecord } from './types'

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(async () => ({ id: 5, name: 'Mã thử' })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAny: () => true }) }))

interface Row extends CrudRecord {
  id: number
  name: string
}

const CONFIG: CrudConfig<Row> = {
  entity: 'product',
  title: 'Sản phẩm',
  unitLabel: 'sản phẩm',
  apiPath: '/api/products',
  storageKey: 'test.own-card',
  columns: [],
  listRoute: '/p',
  detailRoute: (id) => `/p/${id}`,
  hideActivity: true,
  formFields: [
    { name: 'name', label: 'Tên', required: true },
    { name: 'draft', label: 'Thuộc tính', type: 'custom', ownCard: true, render: () => <input aria-label="Dung tích" /> },
  ],
  tabs: [{ key: 'files', label: 'Tệp', sectionOf: 'info', render: () => <div>nội dung tệp</div> }],
}

function renderPage() {
  const router = createMemoryRouter([{ path: '/p/:id', element: <CrudDetailPage config={CONFIG} /> }], { initialEntries: ['/p/5'] })
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
  return router
}

describe('CrudDetailPage with a form field in its own card', () => {
  beforeEach(() => localStorage.clear())

  it('puts the field in a separate open card right after the main info card', async () => {
    renderPage()
    const own = await screen.findByRole('button', { name: /^Thuộc tính/ })
    expect(own).toHaveAttribute('aria-expanded', 'true')
    const heads = screen.getAllByRole('button').filter((b) => b.hasAttribute('aria-expanded')).map((b) => b.textContent)
    expect(heads).toEqual(['Thông tin chung', 'Thuộc tính', 'Tệp'])
    const form = document.querySelector('form')
    expect(form).not.toBeNull()
    if (form) expect(within(form).queryByLabelText('Dung tích')).toBeNull()
  })

  it('keeps typed text when the card is collapsed and leaves the address alone', async () => {
    const router = renderPage()
    await userEvent.type(await screen.findByLabelText('Dung tích'), '500')
    const head = screen.getByRole('button', { name: /^Thuộc tính/ })
    await userEvent.click(head)
    expect(head).toHaveAttribute('aria-expanded', 'false')
    expect(router.state.location.search).toBe('')
    await userEvent.click(head)
    expect(screen.getByLabelText('Dung tích')).toHaveValue('500')
  })
})
