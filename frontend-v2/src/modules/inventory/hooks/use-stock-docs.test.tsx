import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { queryKeys } from '@/shared/constants/query-keys'
import { useStockDocMutations } from './use-stock-docs'

const apiPost = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
}))

function setup() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const invalidate = vi.spyOn(queryClient, 'invalidateQueries')
  const wrapper = ({ children }: { children: ReactNode }) => <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  const { result } = renderHook(() => useStockDocMutations(), { wrapper })
  const invalidatedKeys = () => invalidate.mock.calls.map(([filters]) => JSON.stringify(filters?.queryKey))
  return { result, invalidatedKeys }
}

describe('useStockDocMutations', () => {
  //  F6 bấm thử 15/12 (PN20189): hủy phiếu xong thẻ Lịch sử phê duyệt vẫn *Đang chạy* tới khi tải lại trang.
  it('refreshes the approval cluster after cancelling a doc', async () => {
    apiPost.mockResolvedValue({ posted: true, errors: [], warnings: [], lines: [] })
    const { result, invalidatedKeys } = setup()
    await act(() => result.current.cancel.mutateAsync({ id: 5, reason: 'nhầm', useOriginalDate: false }))
    expect(invalidatedKeys()).toContain(JSON.stringify(queryKeys.approval.all))
    expect(invalidatedKeys()).toContain(JSON.stringify(queryKeys.inventory.stockDocsAll()))
  })

  it('refreshes the list column and the approval cluster after Gửi kiểm duyệt lại', async () => {
    apiPost.mockResolvedValue({ instance_id: 4, state: 1, can_restart: false, my_task_id: null, changed_after_approval: false })
    const { result, invalidatedKeys } = setup()
    await act(() => result.current.startReview.mutateAsync(5))
    expect(invalidatedKeys()).toContain(JSON.stringify(queryKeys.approval.all))
    expect(invalidatedKeys()).toContain(JSON.stringify(queryKeys.inventory.stockDocsAll()))
  })

  //  X1 rà 22/12: ghi sổ, hủy, nhận hàng đổi trạng thái seri. Chưa dọn `stockSerialsAll` nên trong 30 giây hộp chọn seri và màn Số seri
  //  vẫn bày số vừa xuất. Sửa xong đổi `it.fails` thành `it`.
  it.fails.each(['confirm', 'cancel', 'receive'] as const)('refreshes serials after %s', async (action) => {
    apiPost.mockResolvedValue({ posted: true, errors: [], warnings: [], lines: [] })
    const { result, invalidatedKeys } = setup()
    await act(async () => {
      if (action === 'confirm') await result.current.confirm.mutateAsync({ id: 5, acknowledged: false })
      else if (action === 'cancel') await result.current.cancel.mutateAsync({ id: 5, reason: 'nhầm', useOriginalDate: false })
      else await result.current.receive.mutateAsync({ id: 5, payload: { lines: [] } as never })
    })
    expect(invalidatedKeys()).toContain(JSON.stringify(queryKeys.inventory.stockDocsAll()))
    expect(invalidatedKeys()).toContain(JSON.stringify(queryKeys.inventory.stockSerialsAll()))
  })

  it('leaves the approval cluster alone when a confirm is blocked (nothing opened)', async () => {
    apiPost.mockResolvedValue({ posted: false, errors: [], warnings: [{ rule: 3, level: 'warning', message: 'x' }], lines: [] })
    const { result, invalidatedKeys } = setup()
    await act(() => result.current.confirm.mutateAsync({ id: 5, acknowledged: false }))
    expect(invalidatedKeys()).not.toContain(JSON.stringify(queryKeys.approval.all))
  })
})
