import { QueryClient } from '@tanstack/react-query'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const api = vi.hoisted(() => ({ list: vi.fn(), getById: vi.fn() }))
vi.mock('../api/bom-api', () => ({ bomApi: api }))

import { queryKeys } from '@/shared/constants/query-keys'
import { prefetchProductBoms } from './use-boms'

/**
 * duoc-CR-823: nạp trước CHỈ danh sách bản của mã. Chi tiết bản ghi dấu "xem công thức" (duoc-CR-816) nên không bao giờ
 * được gọi từ nạp trước, và nạp lặp khi dữ liệu còn tươi không sinh thêm lượt gọi.
 */
describe('prefetchProductBoms', () => {
  beforeEach(() => {
    api.list.mockReset().mockResolvedValue({ total: 1, items: [{ id: 9, version_no: 1 }] })
    api.getById.mockReset()
  })

  it('gọi đúng danh sách bản của mã vào đúng khóa mà useProductBoms đọc, không gọi chi tiết', async () => {
    const client = new QueryClient()
    prefetchProductBoms(client, 42)
    await vi.waitFor(() => expect(api.list).toHaveBeenCalledTimes(1))
    expect(api.list).toHaveBeenCalledWith({ product_id: 42, sort_by: 'version_no', sort_dir: 'desc', page_size: 200 })
    const key = queryKeys.production.boms({ product_id: 42, sort_by: 'version_no', sort_dir: 'desc', page_size: 200 })
    await vi.waitFor(() => expect(client.getQueryData(key)).toBeDefined())
    expect(api.getById).not.toHaveBeenCalled()
  })

  it('rê tới rê lui khi dữ liệu còn tươi không gọi lại', async () => {
    const client = new QueryClient()
    prefetchProductBoms(client, 42)
    await vi.waitFor(() => expect(api.list).toHaveBeenCalledTimes(1))
    await vi.waitFor(() => expect(client.isFetching()).toBe(0))
    prefetchProductBoms(client, 42)
    prefetchProductBoms(client, 42)
    await new Promise((r) => setTimeout(r, 20))
    expect(api.list).toHaveBeenCalledTimes(1)
  })

  it('id không hợp lệ (0 hoặc âm) thì không gọi gì', async () => {
    const client = new QueryClient()
    prefetchProductBoms(client, 0)
    prefetchProductBoms(client, -3)
    await new Promise((r) => setTimeout(r, 10))
    expect(api.list).not.toHaveBeenCalled()
  })
})
