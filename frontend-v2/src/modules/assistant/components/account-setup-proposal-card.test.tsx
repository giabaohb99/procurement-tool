import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { assistantApi } from '../api/assistant-api'
import type { AccountSetupProposal } from '../types/assistant'
import { clearProposalResults } from '../utils/proposal-results'
import { AccountSetupProposalCard } from './account-setup-proposal-card'

/**
 * BM-037 (plan 261225-the-bo-tai-khoan-bam-lai, bài kiểm 9): máy chủ trả lỗi thì câu lỗi nằm trong thẻ và không còn nút Xác nhận;
 * lỗi mạng thì nút còn để bấm lại; bấm lại khi tài khoản đã đúng thì báo không ghi thêm.
 */

vi.mock('../api/assistant-api', () => ({
  assistantApi: { confirmAccountSetup: vi.fn() },
}))

const confirmMock = vi.mocked(assistantApi.confirmAccountSetup)

const proposal: AccountSetupProposal = {
  kind: 'account_setup_proposal',
  target_label: 'NV001',
  employee: { code: 'NV001', full_name: 'Nhân sự A', department: 'Phòng thu mua', position: '', has_account: true, account_active: true },
  lines: [
    { kind: 'role', role_code: 'staff', label: 'Nhân viên', status: 'không đổi' },
    { kind: 'role', role_code: 'buyer', label: 'Nhân viên thu mua', status: 'thêm' },
  ],
  warnings: [],
  changed: 1,
  confirm_token: 'tok',
  url: '/system/users/7/permissions',
}

const CHANGED = 'Vai trò hoặc phạm vi của tài khoản này đã đổi sau lúc đề xuất. Chưa ghi gì. Mở phân quyền để xem, rồi nhờ Trợ lý đề xuất lại.'

function httpError(status: number, message: string) {
  return Object.assign(new Error(`Request failed with status code ${status}`), {
    isAxiosError: true,
    response: { status, data: { success: false, detail: message, message } },
  })
}

function build() {
  render(
    <MemoryRouter>
      <AccountSetupProposalCard proposal={proposal} onDismiss={vi.fn()} />
    </MemoryRouter>,
  )
}

beforeEach(() => {
  confirmMock.mockReset()
  clearProposalResults()
})

describe('AccountSetupProposalCard (BM-037)', () => {
  it('409: the reason stays inside the card and the Xác nhận button is gone', async () => {
    confirmMock.mockRejectedValue(httpError(409, CHANGED))
    const user = userEvent.setup()
    build()

    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('đã đổi sau lúc đề xuất')
    expect(screen.queryByRole('button', { name: 'Xác nhận' })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phân quyền' })).toBeEnabled()
    expect(screen.getByRole('button', { name: /Bỏ qua/ })).toBeEnabled()
  })

  it('network error: the button stays so the user can press again', async () => {
    confirmMock.mockRejectedValue(new Error('Network Error'))
    const user = userEvent.setup()
    build()

    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Mất kết nối tới máy chủ')
    expect(screen.getByRole('button', { name: 'Xác nhận' })).toBeEnabled()
  })

  it('already_done: says the account is already as proposed, no error', async () => {
    confirmMock.mockResolvedValue({ target_label: 'NV001', roles: ['Nhân viên', 'Nhân viên thu mua'], updated: [], url: proposal.url, already_done: true })
    const user = userEvent.setup()
    build()

    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))

    expect(await screen.findByText('Tài khoản NV001 đã đúng như đề xuất, không ghi thêm.')).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Xác nhận' })).not.toBeInTheDocument()
  })

  it('a double click sends one request', async () => {
    let resolve: (value: Awaited<ReturnType<typeof assistantApi.confirmAccountSetup>>) => void = () => {}
    confirmMock.mockReturnValue(new Promise((r) => (resolve = r)))
    build()
    const button = screen.getByRole('button', { name: 'Xác nhận' })
    button.click()
    button.click()
    resolve({ target_label: 'NV001', roles: ['Nhân viên thu mua'], updated: ['thêm Nhân viên thu mua'], url: proposal.url })

    expect(await screen.findByText(/Bộ tài khoản NV001/)).toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })

  it('a rebuilt card (bubble closed and opened, or restored after reload) remembers it is done', async () => {
    confirmMock.mockResolvedValue({ target_label: 'NV001', roles: ['Nhân viên thu mua'], updated: ['thêm Nhân viên thu mua'], url: proposal.url })
    const user = userEvent.setup()
    build()
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText(/Bộ tài khoản NV001/)).toBeInTheDocument()

    cleanup()
    build()
    expect(screen.getByText(/Bộ tài khoản NV001/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Xác nhận' })).not.toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })
})
