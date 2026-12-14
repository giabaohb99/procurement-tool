import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AxiosError, type AxiosAdapter } from 'axios'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { httpClient } from '@/core/api/http-client'
import type { BomDetail } from '../types/bom'
import { BomLifecycleActions } from './bom-lifecycle-actions'

const state = vi.hoisted(() => ({ toastError: vi.fn(), confirm: vi.fn() }))

vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: (m: string) => state.toastError(m) } }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => e === 'bom' && ['read', 'approve'].includes(a) }),
}))

const bom = { id: 5, code: 'BDM_X_01', product_id: 7, version_no: 2, status: 2, is_default: false, replaces_bom_id: null, lines: [], warnings: [] } as unknown as BomDetail

describe('BomLifecycleActions error toast', () => {
  const original = httpClient.defaults.adapter

  beforeEach(() => {
    vi.clearAllMocks()
    state.confirm.mockResolvedValue(true)
    // Máy chủ trả 409 thật qua httpClient, để interceptor chạy như ở trình duyệt.
    httpClient.defaults.adapter = ((config) =>
      Promise.reject(
        new AxiosError('conflict', '409', config, null, {
          status: 409, statusText: 'Conflict', headers: {}, config,
          data: { success: false, error: { message: 'Bản đang bị khóa' } },
        } as never),
      )) as AxiosAdapter
  })
  afterEach(() => {
    httpClient.defaults.adapter = original
  })

  it('shows exactly one toast, in the screen wording, when activating hits a 409', async () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <BomLifecycleActions bom={bom} exportScope={null} />
      </QueryClientProvider>,
    )
    fireEvent.click(screen.getByRole('button', { name: 'Lên hiệu lực' }))
    await waitFor(() => expect(state.toastError).toHaveBeenCalled())
    await new Promise((r) => setTimeout(r, 50))
    expect(state.toastError).toHaveBeenCalledTimes(1)
    expect(state.toastError).toHaveBeenCalledWith('Đang có người sửa định mức, thử lại sau ít giây')
  })
})
