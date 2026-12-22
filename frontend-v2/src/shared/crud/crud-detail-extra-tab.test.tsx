import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudDetailPage } from './crud-detail-page'
import type { CrudConfig, CrudRecord } from './types'

const api = vi.hoisted(() => ({ get: vi.fn(), patch: vi.fn() }))
vi.mock('@/core/api', async (orig) => ({
  ...(await orig<object>()),
  apiGet: (...a: unknown[]) => api.get(...a),
  apiPatch: (...a: unknown[]) => api.patch(...a),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))

const config = {
  entity: 'contract', title: 'Hợp đồng', unitLabel: 'hợp đồng', apiPath: '/api/x', hideActivity: true, columns: [],
  extraBeside: true, extraTabLabel: 'Tệp',
  formFields: [{ name: 'title', label: 'Tên', type: 'text', required: true }],
  renderExtra: () => <p>phần bên cạnh</p>,
} as unknown as CrudConfig<CrudRecord>

const show = (url: string) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <Routes><Route path="/x/:id" element={<CrudDetailPage config={config} />} /></Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )

describe('extraTabLabel', () => {
  beforeEach(() => {
    api.get.mockReset().mockResolvedValue({ id: 1, title: 'A' })
    api.patch.mockReset().mockResolvedValue({ id: 1, title: 'B' })
  })

  it('keeps unsaved typing when switching parts, and still saves from the other part', async () => {
    show('/x/1')
    await waitFor(() => expect(screen.getByLabelText(/Tên/)).toHaveValue('A'))
    fireEvent.change(screen.getByLabelText(/Tên/), { target: { value: 'B' } })
    await userEvent.click(screen.getByRole('tab', { name: 'Tệp' }))
    expect(screen.getByRole('tab', { name: 'Tệp' })).toHaveAttribute('aria-selected', 'true')
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(api.patch).toHaveBeenCalled())
    expect(api.patch.mock.calls[0][1]).toMatchObject({ title: 'B' })
  })

  it('opens the form part when saving hits an invalid field hidden behind the other part', async () => {
    show('/x/1?tab=extra')
    await waitFor(() => expect(screen.getByLabelText(/Tên/)).toHaveValue('A'))
    fireEvent.change(screen.getByLabelText(/Tên/), { target: { value: '' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(screen.getByRole('tab', { name: 'Thông tin' })).toHaveAttribute('aria-selected', 'true'))
    expect(api.patch).not.toHaveBeenCalled()
  })
})
