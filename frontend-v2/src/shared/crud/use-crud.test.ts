import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { renderHook, waitFor } from '@testing-library/react'
import { createElement, type ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

const apiGet = vi.hoisted(() => vi.fn())
vi.mock('@/core/api', () => ({ apiGet, apiPost: vi.fn(), apiPatch: vi.fn(), apiDelete: vi.fn() }))

import { getCrudDetailKey, getCrudQueryKey, getCrudRootKey, invalidateCrudRoots, useCrudList } from './use-crud'

/**
 * B-09 (CR-142) dời khóa cache của lớp CRUD từ mảng viết tay sang ba helper.
 * Cả `useCrudSave` lẫn `useCrudDelete` chỉ `invalidateQueries` theo GỐC
 * `getCrudRootKey`, tin rằng nó là tiền tố của khóa danh sách và khóa chi tiết.
 * Nếu một helper lệch một phần tử thì tạo/sửa/xóa xong màn danh sách KHÔNG tự
 * làm mới — lỗi âm thầm, cổng typecheck vẫn xanh. Test này khóa đúng chỗ đó.
 */
describe('khóa cache lớp CRUD', () => {
  const api = '/api/warehouses'

  it('gốc là tiền tố của cả khóa danh sách lẫn khóa chi tiết', () => {
    const root = getCrudRootKey(api)
    const list = getCrudQueryKey(api, { page: 1 })
    const detail = getCrudDetailKey(api, 7)

    // khớp tiền tố: từng phần tử của gốc phải trùng đầu mảng khóa con
    expect(list.slice(0, root.length)).toEqual([...root])
    expect(detail.slice(0, root.length)).toEqual([...root])
  })

  it('khóa danh sách bỏ trống tham số vẫn ra object rỗng, không phải undefined', () => {
    // undefined ở cuối mảng làm khóa danh sách rỗng KHÁC khóa có tham số →
    // cache hai lần cho cùng một màn. Chốt mặc định là `{}`.
    expect(getCrudQueryKey(api)).toEqual(['crud', api, {}])
  })

  it('khóa chi tiết chèn "detail" nên không đụng khóa danh sách theo tham số', () => {
    // nếu thiếu segment 'detail', chi tiết id=7 trùng khóa danh sách params=7
    expect(getCrudDetailKey(api, 7)).toEqual(['crud', api, 'detail', 7])
    expect(getCrudDetailKey(api, 7)).not.toEqual(getCrudQueryKey(api, { id: 7 }))
  })

  it('invalidate theo GỐC quét trúng cả danh sách lẫn chi tiết CÙNG apiPath', () => {
    const client = new QueryClient()
    client.setQueryData(getCrudQueryKey(api, { page: 1 }), { items: [] })
    client.setQueryData(getCrudDetailKey(api, 7), { id: 7 })

    void client.invalidateQueries({ queryKey: getCrudRootKey(api) })

    expect(client.getQueryState(getCrudQueryKey(api, { page: 1 }))?.isInvalidated).toBe(true)
    expect(client.getQueryState(getCrudDetailKey(api, 7))?.isInvalidated).toBe(true)
  })

  it('invalidate GỐC của apiPath này KHÔNG đụng apiPath khác', () => {
    const client = new QueryClient()
    const other = '/api/units'
    client.setQueryData(getCrudQueryKey(other, { page: 1 }), { items: [] })

    void client.invalidateQueries({ queryKey: getCrudRootKey(api) })

    expect(client.getQueryState(getCrudQueryKey(other, { page: 1 }))?.isInvalidated).toBe(false)
  })
})

/**
 * Regression (HR Lịch làm việc): Gán lịch đổi `assignment_count` của Mẫu lịch, mà
 * hook chỉ dọn cache của CHÍNH apiPath nên cảnh báo "Mẫu đang gán n nơi" cũ rích.
 */
describe('invalidateCrudRoots', () => {
  const own = '/api/work-schedule-assignments'
  const other = '/api/work-schedules'

  function seed() {
    const client = new QueryClient()
    client.setQueryData(getCrudQueryKey(own, { page: 1 }), { items: [] })
    client.setQueryData(getCrudQueryKey(other, { page: 1 }), { items: [] })
    client.setQueryData(getCrudDetailKey(other, 3), { id: 3 })
    return client
  }

  it('dọn cả apiPath của mình lẫn các gốc khai thêm, gồm cả chi tiết', () => {
    const client = seed()
    invalidateCrudRoots(client, own, [other])
    expect(client.getQueryState(getCrudQueryKey(own, { page: 1 }))?.isInvalidated).toBe(true)
    expect(client.getQueryState(getCrudQueryKey(other, { page: 1 }))?.isInvalidated).toBe(true)
    expect(client.getQueryState(getCrudDetailKey(other, 3))?.isInvalidated).toBe(true)
  })

  it('không khai gốc thêm (hoặc mảng rỗng) thì bảng khác không bị đụng', () => {
    for (const extra of [undefined, []]) {
      const client = seed()
      invalidateCrudRoots(client, own, extra)
      expect(client.getQueryState(getCrudQueryKey(own, { page: 1 }))?.isInvalidated).toBe(true)
      expect(client.getQueryState(getCrudQueryKey(other, { page: 1 }))?.isInvalidated).toBe(false)
    }
  })
})

/** duoc-CR-823: `staleTime` tùy chọn của danh sách; ghi xong vẫn làm mới ngay dù còn "tươi". */
describe('useCrudList staleTime', () => {
  const wrap = (client: QueryClient) => ({ children }: { children: ReactNode }) =>
    createElement(QueryClientProvider, { client }, children)

  it('có staleTime thì mount lại trong thời hạn không gọi API lần nữa', async () => {
    apiGet.mockReset().mockResolvedValue({ total: 0, items: [] })
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    const first = renderHook(() => useCrudList('/api/x', { page: 1 }, { staleTime: 60_000 }), { wrapper: wrap(client) })
    await waitFor(() => expect(first.result.current.isSuccess).toBe(true))
    first.unmount()
    const second = renderHook(() => useCrudList('/api/x', { page: 1 }, { staleTime: 60_000 }), { wrapper: wrap(client) })
    await waitFor(() => expect(second.result.current.isSuccess).toBe(true))
    expect(apiGet).toHaveBeenCalledTimes(1)
  })

  it('invalidate theo gốc vẫn làm mới ngay dù staleTime còn hạn (ghi xong thấy dữ liệu mới)', async () => {
    apiGet.mockReset().mockResolvedValue({ total: 0, items: [] })
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    const view = renderHook(() => useCrudList('/api/x', { page: 1 }, { staleTime: 60_000 }), { wrapper: wrap(client) })
    await waitFor(() => expect(view.result.current.isSuccess).toBe(true))
    invalidateCrudRoots(client, '/api/x')
    await waitFor(() => expect(apiGet).toHaveBeenCalledTimes(2))
  })

  it('không khai staleTime thì dùng mặc định của client (không ghi đè)', async () => {
    apiGet.mockReset().mockResolvedValue({ total: 0, items: [] })
    const client = new QueryClient({ defaultOptions: { queries: { retry: false, staleTime: 0 } } })
    const first = renderHook(() => useCrudList('/api/y'), { wrapper: wrap(client) })
    await waitFor(() => expect(first.result.current.isSuccess).toBe(true))
    first.unmount()
    renderHook(() => useCrudList('/api/y'), { wrapper: wrap(client) })
    await waitFor(() => expect(apiGet).toHaveBeenCalledTimes(2))
  })
})
