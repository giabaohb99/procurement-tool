import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { queryKeys } from '@/shared/constants/query-keys'
import { useReceivingMutations } from './use-receiving'

const api = vi.hoisted(() => ({ recordReceipt: vi.fn(), cancelReceipt: vi.fn(), correctReceipt: vi.fn() }))
vi.mock('../api/receiving-api', () => ({ receivingApi: api }))

/** X1 rà 22/12/2026: ghi, sửa, hủy lần nhận đổi trạng thái seri; không làm mới thì hộp chọn và màn Số seri còn bày số cũ. */
describe('useReceivingMutations', () => {
  it.each(['record', 'correct', 'cancel'] as const)('refreshes serials and balances after %s', async (action) => {
    api.recordReceipt.mockResolvedValue({})
    api.correctReceipt.mockResolvedValue({})
    api.cancelReceipt.mockResolvedValue({})
    const queryClient = new QueryClient()
    const invalidate = vi.spyOn(queryClient, 'invalidateQueries')
    const wrapper = ({ children }: { children: ReactNode }) => <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    const { result } = renderHook(() => useReceivingMutations(), { wrapper })
    await act(async () => {
      if (action === 'record') await result.current.record.mutateAsync({ poId: 1, payload: {} as never })
      else if (action === 'correct') await result.current.correct.mutateAsync({ docId: 5 } as never)
      else await result.current.cancel.mutateAsync({ docId: 5, reason: 'nhầm' })
    })
    const keys = invalidate.mock.calls.map(([filters]) => JSON.stringify(filters?.queryKey))
    expect(keys).toContain(JSON.stringify(queryKeys.inventory.stockSerialsAll()))
    expect(keys).toContain(JSON.stringify(queryKeys.inventory.stockBalancesAll()))
  })
})
