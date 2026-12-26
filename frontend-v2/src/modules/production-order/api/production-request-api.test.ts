import { beforeEach, describe, expect, it, vi } from 'vitest'

const { apiGet, downloadFile } = vi.hoisted(() => ({ apiGet: vi.fn(), downloadFile: vi.fn() }))
vi.mock('@/core/api', () => ({ apiGet, apiPost: vi.fn(), apiPut: vi.fn(), downloadFile }))
vi.mock('./data-source', () => ({ isMock: () => false }))

import { productionRequestApi } from './production-request-api'

beforeEach(() => vi.clearAllMocks())

/** Dạng trả lấy theo `request_query.py` và `preview_service.py` của máy chủ. */
describe('productionRequestApi khi nối máy chủ', () => {
  it('phần trăm máy chủ trả dạng chuỗi thành số tròn, chưa duyệt vẫn là null', async () => {
    apiGet.mockResolvedValue({ total: 2, status_counts: {}, items: [{ received_pct: '33.33' }, { received_pct: null }] })
    const page = await productionRequestApi.list({ page: 1, page_size: 20 })
    expect(page.items.map((row) => row.received_pct)).toEqual([33, null])
  })

  it('người duyệt ghép từ các chặng của luồng', async () => {
    const step = { name: 'Trưởng phòng', unresolved_reason: '', approvers: [{ name: 'Người A' }, { name: 'Người B' }] }
    apiGet.mockResolvedValue({ mode: 'flow', steps: [step, { ...step, approvers: [], unresolved_reason: 'Chưa có người duyệt' }] })
    expect((await productionRequestApi.approverPreview(1)).name).toBe('Người A hoặc Người B, rồi Chưa có người duyệt')
    apiGet.mockResolvedValue({ mode: 'legacy', steps: [] })
    expect((await productionRequestApi.approverPreview(1)).name).toBe('Chưa khai luồng duyệt')
  })

  it('ô chọn mã hàng đòi loại Thành phẩm, kẻo máy chủ chỉ trả mã của Thu mua', async () => {
    apiGet.mockResolvedValueOnce({ items: [{ id: 5, code: 'HH-A', name: 'A', item_group: 'Thuốc', unit: 'Chai' }] })
    apiGet.mockRejectedValueOnce(new Error('đường gợi ý quy cách hỏng'))
    const [product] = await productionRequestApi.products('hh')
    expect(apiGet.mock.calls[0][1].params).toMatchObject({ search: 'hh', item_role: 4, is_active: true })
    expect(product).toMatchObject({ id: 5, category_name: 'Thuốc', unit_name: 'Chai', legal_name: '', pack_size: 0 })
  })

  it('điền sẵn quy cách thùng theo từng mã, mã chưa có thì 0', async () => {
    apiGet.mockResolvedValueOnce({ items: [{ id: 5, code: 'A', name: 'A' }, { id: 6, code: 'B', name: 'B' }] })
    apiGet.mockResolvedValueOnce([{ product_id: 6, pack_size: 0 }, { product_id: 5, pack_size: 120 }])
    const products = await productionRequestApi.products('')
    expect(apiGet.mock.lastCall).toEqual(['/api/production-requests/meta/pack-sizes', { params: { product_ids: '5,6' } }])
    expect(products.map((product) => product.pack_size)).toEqual([120, 0])
  })

  it('không tìm thấy mã nào thì không hỏi quy cách', async () => {
    apiGet.mockResolvedValueOnce({ items: [] })
    expect(await productionRequestApi.products('zzz')).toEqual([])
    expect(apiGet).toHaveBeenCalledTimes(1)
  })

  it('ô lọc Người lập đọc được mảng trả thẳng, không phân trang', async () => {
    apiGet.mockResolvedValue([{ id: 7, name: 'Nhân viên 1' }])
    expect(await productionRequestApi.options('requester')).toMatchObject([{ id: 7, name: 'Nhân viên 1' }])
    expect(apiGet.mock.lastCall?.[0]).toBe('/api/production-requests/meta/requesters')
  })

  it('ô Công ty của trang lập chỉ lấy công ty trong phạm vi người lập', async () => {
    apiGet.mockResolvedValue([{ id: 1, name: 'Công ty A' }])
    expect(await productionRequestApi.options('own_company')).toMatchObject([{ id: 1, name: 'Công ty A' }])
    expect(apiGet.mock.lastCall?.[0]).toBe('/api/production-requests/meta/companies')
    expect(apiGet.mock.lastCall?.[1].params).not.toHaveProperty('request_id')
    await productionRequestApi.options('own_company', 24)
    expect(apiGet.mock.lastCall?.[1].params).toMatchObject({ request_id: 24 })
  })

  it('xuất Excel chỉ gửi ids khi có chọn dòng', async () => {
    await productionRequestApi.export({ status: '20' })
    expect(downloadFile.mock.lastCall?.[2]).toEqual({ status: '20' })
    await productionRequestApi.export({ status: '20' }, [3, 5])
    expect(downloadFile.mock.lastCall?.[2]).toEqual({ status: '20', ids: '3,5' })
  })
})
