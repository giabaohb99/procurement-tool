import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { renderHook, waitFor } from '@testing-library/react'
import type { ReactNode } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ALL_ITEM_ROLES } from '../utils/item-roles'
import { useBomComponentSearch } from './use-bom-component-search'

const apiGet = vi.hoisted(() => vi.fn())
vi.mock('@/core/api', () => ({ apiGet: (...a: unknown[]) => apiGet(...a) }))

let client: QueryClient
const wrapper = ({ children }: { children: ReactNode }) => <QueryClientProvider client={client}>{children}</QueryClientProvider>

beforeEach(() => {
  apiGet.mockReset()
  client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
})

describe('useBomComponentSearch', () => {
  it('asks for all six item roles, active only, no total count, 30 rows', async () => {
    apiGet.mockResolvedValue({ items: [{ id: 1, code: 'AB', name: 'x' }] })
    const { result } = renderHook(() => useBomComponentSearch('AB', true), { wrapper })
    await waitFor(() => expect(result.current.products).toHaveLength(1), { timeout: 2000 })
    expect(apiGet).toHaveBeenCalledWith('/api/products', { params: { search: 'AB', item_role: ALL_ITEM_ROLES, is_active: true, with_total: false, page_size: 30 } })
  })

  it('does not call the server for empty, one-character or whitespace keywords, nor when disabled', async () => {
    for (const keyword of ['', 'A', '   ', ' A ']) renderHook(() => useBomComponentSearch(keyword, true), { wrapper })
    renderHook(() => useBomComponentSearch('ABCD', false), { wrapper })
    await new Promise((r) => setTimeout(r, 450))
    expect(apiGet).not.toHaveBeenCalled()
  })

  it('reports a failed search instead of pretending there are no results', async () => {
    apiGet.mockRejectedValue(new Error('500'))
    const { result } = renderHook(() => useBomComponentSearch('ABC', true), { wrapper })
    await waitFor(() => expect(result.current.isError).toBe(true), { timeout: 2000 })
    expect(result.current.products).toEqual([])
  })
})
