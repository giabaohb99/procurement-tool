import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, renderHook, waitFor } from '@testing-library/react'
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
  const base = { is_active: true, with_total: false, sort_by: 'code', page_size: 30 }
  const fullPage = Array.from({ length: 30 }, (_, i) => ({ id: i + 1, code: `M${i}`, name: 'x' }))

  it('lists codes before anything is typed, narrowed to the browse roles', async () => {
    apiGet.mockResolvedValue({ items: [{ id: 1, code: 'AB', name: 'x' }] })
    const { result } = renderHook(() => useBomComponentSearch('', true, '1'), { wrapper })
    await waitFor(() => expect(result.current.products).toHaveLength(1), { timeout: 2000 })
    expect(apiGet).toHaveBeenCalledWith('/api/products', { params: { ...base, item_role: '1', page: 1 } })
  })

  it('searches all six item roles once something is typed, even one character', async () => {
    apiGet.mockResolvedValue({ items: [] })
    renderHook(() => useBomComponentSearch('A', true, '1'), { wrapper })
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/products', { params: { ...base, search: 'A', item_role: ALL_ITEM_ROLES, page: 1 } }), { timeout: 2000 })
  })

  it('loads the next page after a full page and stops after a short one', async () => {
    apiGet.mockResolvedValueOnce({ items: fullPage }).mockResolvedValueOnce({ items: [{ id: 99, code: 'Z', name: 'z' }] })
    const { result } = renderHook(() => useBomComponentSearch('', true), { wrapper })
    await waitFor(() => expect(result.current.products).toHaveLength(30))
    act(() => result.current.loadMore())
    await waitFor(() => expect(result.current.products).toHaveLength(31))
    act(() => result.current.loadMore())
    expect(apiGet).toHaveBeenCalledTimes(2)
  })

  it('does not call the server while the picker is closed', async () => {
    renderHook(() => useBomComponentSearch('', false), { wrapper })
    renderHook(() => useBomComponentSearch('ABCD', false), { wrapper })
    await new Promise((r) => setTimeout(r, 350))
    expect(apiGet).not.toHaveBeenCalled()
  })

  it('reports a failed search instead of pretending there are no results', async () => {
    apiGet.mockRejectedValue(new Error('500'))
    const { result } = renderHook(() => useBomComponentSearch('ABC', true), { wrapper })
    await waitFor(() => expect(result.current.isError).toBe(true), { timeout: 2000 })
    expect(result.current.products).toEqual([])
  })
})
