import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { VpnAccountCreateDialog } from './vpn-account-create-dialog'

const apiGet = vi.fn()
const apiPost = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiPut: vi.fn(),
  apiDelete: vi.fn(),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }))

const candidates = [
  { id: 1, code: 'NSU100', full_name: 'Nguyễn Sẵn Sàng', email: 'ss@dego.vn', company_name: 'DEGO', department_name: 'Kế toán', blocker: '' },
  { id: 2, code: 'NSU200', full_name: 'Trần Thiếu Mail', email: '', company_name: 'DEGO', department_name: 'Kế toán', blocker: 'Hồ sơ chưa có email' },
]

function renderDialog(onClose = vi.fn()) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <VpnAccountCreateDialog onClose={onClose} />
    </QueryClientProvider>,
  )
  return { onClose }
}

async function pick(name: string) {
  await userEvent.click(await screen.findByRole('combobox'))
  await userEvent.click(await screen.findByText(name))
}

beforeEach(() => {
  apiGet.mockReset().mockResolvedValue(candidates)
  apiPost.mockReset().mockResolvedValue(null)
})

describe('VpnAccountCreateDialog', () => {
  it('locks the submit button and says why when the profile cannot get an account yet', async () => {
    renderDialog()
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/vpn/accounts/candidates'))
    await pick('Trần Thiếu Mail')
    expect(screen.getByText('Chưa cấp được: Hồ sơ chưa có email.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Cấp tài khoản' })).toBeDisabled()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('sends the ERP employee id once, even on a double click, then closes', async () => {
    const { onClose } = renderDialog()
    await pick('Nguyễn Sẵn Sàng')
    const submit = screen.getByRole('button', { name: 'Cấp tài khoản' })
    expect(submit).toBeEnabled()
    await userEvent.dblClick(submit)
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(apiPost).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledWith('/api/vpn/accounts', { employee_id: 1 })
  })
})
