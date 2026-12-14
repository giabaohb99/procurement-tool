import { act, renderHook } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { MAX_APPROVE_SUPPLIER_CODES, useApproveSupplierCodes } from './use-approve-supplier-codes'

const state = vi.hoisted(() => ({ approve: vi.fn(), confirm: vi.fn(), toastError: vi.fn(), toastSuccess: vi.fn() }))

vi.mock('./use-product-supplier-codes', () => ({ useSupplierCodeMutations: () => ({ approve: { isPending: false, mutateAsync: state.approve } }) }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('sonner', () => ({ toast: { error: (m: string) => state.toastError(m), success: (m: string) => state.toastSuccess(m) } }))

const ids = (n: number) => Array.from({ length: n }, (_, i) => i + 1)

describe('useApproveSupplierCodes', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    state.confirm.mockResolvedValue(true)
    state.approve.mockResolvedValue({ approved: [1], skipped: [], approved_count: 1, skipped_count: 0 })
  })

  it('a batch over the cap toasts and never calls the API (no silent return)', async () => {
    const { result } = renderHook(() => useApproveSupplierCodes())
    let ok = true
    await act(async () => { ok = await result.current.approve(ids(MAX_APPROVE_SUPPLIER_CODES + 1)) })
    expect(ok).toBe(false)
    expect(state.toastError).toHaveBeenCalledWith(expect.stringContaining('tối đa 500'))
    expect(state.approve).not.toHaveBeenCalled()
    expect(state.confirm).not.toHaveBeenCalled()
  })

  it('exactly the cap is allowed after confirmation', async () => {
    const { result } = renderHook(() => useApproveSupplierCodes())
    await act(async () => { await result.current.approve(ids(MAX_APPROVE_SUPPLIER_CODES)) })
    expect(state.approve).toHaveBeenCalledTimes(1)
  })

  it('a batch asks first and a cancelled prompt approves nothing', async () => {
    state.confirm.mockResolvedValue(false)
    const { result } = renderHook(() => useApproveSupplierCodes())
    let ok = true
    await act(async () => { ok = await result.current.approve([1, 2]) })
    expect(ok).toBe(false)
    expect(state.approve).not.toHaveBeenCalled()
  })

  it('a single row approves without asking and keeps the backend error text on 400', async () => {
    const { result } = renderHook(() => useApproveSupplierCodes())
    await act(async () => { await result.current.approve([7]) })
    expect(state.confirm).not.toHaveBeenCalled()
    expect(state.approve).toHaveBeenCalledWith([7])
    state.approve.mockRejectedValue({ response: { status: 400, data: { error: { message: 'Câu A; câu B' } } }, message: 'Câu A; câu B' })
    await act(async () => { await result.current.approve([7]) })
    expect(result.current.errorText).toBe('Câu A; câu B')
  })
})
