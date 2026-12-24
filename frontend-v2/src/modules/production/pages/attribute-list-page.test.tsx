import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Attribute } from '../types/attribute'
import { AttributeListPage } from './attribute-list-page'

const api = vi.hoisted(() => ({ list: vi.fn(), listUsage: vi.fn(), listGroupRefs: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('../api/attribute-api', () => ({ attributeApi: api }))

const attribute = (id: number): Attribute => ({
  id, code: `a${id}`, name: `Thông số ${String(id).padStart(2, '0')}`, data_type: 1, data_type_label: 'Chữ', unit_id: null, unit_name: '', is_system: false, sort_order: id, is_active: true, options: [],
})
const show = () =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter><AttributeListPage /></MemoryRouter>
    </QueryClientProvider>,
  )

describe('AttributeListPage', () => {
  beforeEach(() => {
    api.list.mockResolvedValue(Array.from({ length: 45 }, (_, i) => attribute(i + 1)))
    api.listUsage.mockResolvedValue([])
    api.listGroupRefs.mockResolvedValue([])
  })

  it('shows one page at a time and searches the whole list, back on page one', async () => {
    show()
    expect(await screen.findByText('Thông số 01')).toBeInTheDocument()
    expect(screen.queryByText('Thông số 21')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: /3$/ }))
    expect(await screen.findByText('Thông số 45')).toBeInTheDocument()
    expect(screen.queryByText('Thông số 01')).toBeNull()
    fireEvent.change(screen.getByLabelText('Tìm thuộc tính'), { target: { value: 'thong so 0' } })
    expect(await screen.findByText('Thông số 01')).toBeInTheDocument()
    expect(screen.queryByText('Thông số 45')).toBeNull()
  })
})
