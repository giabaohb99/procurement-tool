import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { assistantApi } from '../api/assistant-api'
import type { AccountSetupProposal, ProposalStatus, StockDraftProposal, UpdateProposal } from '../types/assistant'
import { clearProposalResults } from '../utils/proposal-results'
import type { UpdateOffer } from '../utils/reply-offers'
import { ReplyOffers } from './reply-offers'
import { STATUS_UNCHECKED } from './restored-proposal-gate'

/**
 * Thẻ lấy lại từ tin đã lưu sau khi tải trang (plan 261225 thẻ còn sau khi tải lại, mục 4.4, bài kiểm 8).
 *
 * Chỗ dễ lủng:
 * - Hiện nút trước khi biết thẻ còn dùng được: đã lập phiếu rồi mà nút sáng lại.
 * - `changed` / `expired` vẫn còn nút chính.
 * - Hỏi tình trạng lỗi: thẻ phiếu mất nút (máy chủ vẫn chặn khi bấm, không cần), thẻ lập bộ tài khoản lại còn nút (không được).
 * - Thẻ của lượt sống cũng đi hỏi tình trạng (thừa một lượt gọi).
 */

vi.mock('../api/assistant-api', () => ({
  assistantApi: { proposalStatus: vi.fn(), confirmStockDraft: vi.fn(), confirmAccountSetup: vi.fn(), confirmUpdate: vi.fn() },
}))

const statusMock = vi.mocked(assistantApi.proposalStatus)

const stockDraft: StockDraftProposal = {
  kind: 'stock_draft_proposal',
  entity: 'stock_doc',
  entity_label: 'phiếu kho',
  title: 'Phiếu xuất',
  summary: [{ label: 'Kho', value: 'Kho DEMO' }],
  warnings: [],
  assumptions: [],
  confirm_token: 'tok-sd',
}

const update: UpdateProposal = {
  kind: 'update_proposal',
  entity: 'vehicle_booking',
  entity_label: 'phiếu đặt xe',
  code: 'DX-DEMO-1',
  doc_status_label: 'Nháp',
  changes: [{ field: 'purpose', label: 'Mục đích', old: 'Đi kho', new: 'Đi cảng' }],
  confirm_token: 'tok-up',
  url: '/booking/1',
}

const account: AccountSetupProposal = {
  kind: 'account_setup_proposal',
  target_label: 'NV001',
  employee: { code: 'NV001', full_name: 'Nhân sự A', department: 'Phòng thu mua', position: '', has_account: true, account_active: true },
  lines: [{ kind: 'role', role_code: 'buyer', label: 'Nhân viên thu mua', status: 'thêm' }],
  warnings: [],
  changed: 1,
  confirm_token: 'tok-acc',
  url: '/system/users/7/permissions',
}

function offer(proposal: UpdateOffer['proposal'], restored = true): UpdateOffer {
  return { conversationId: 9, proposal, messageId: 2, ...(restored ? { restored: true } : {}) }
}

function status(state: ProposalStatus['state'], message = '', result: ProposalStatus['result'] = null): ProposalStatus {
  return { state, message, result }
}

function build(item: UpdateOffer) {
  const onDismiss = vi.fn()
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <ReplyOffers draft={null} file={null} update={item} onDismissUpdate={onDismiss} conversationId={9} busy={false} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return { onDismiss }
}

beforeEach(() => {
  statusMock.mockReset()
  clearProposalResults()
})

describe('thẻ lấy lại sau khi tải trang', () => {
  it('shows the summary without buttons while asking', async () => {
    statusMock.mockReturnValue(new Promise(() => {}))
    build(offer(stockDraft))
    expect(await screen.findByText(/Đang kiểm đề xuất này/)).toBeInTheDocument()
    expect(screen.getByText('Kho DEMO')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Lập phiếu nháp/ })).not.toBeInTheDocument()
    expect(statusMock).toHaveBeenCalledWith('tok-sd')
  })

  it('open: the normal card with its button', async () => {
    statusMock.mockResolvedValue(status('open'))
    build(offer(stockDraft))
    expect(await screen.findByRole('button', { name: /Lập phiếu nháp/ })).toBeEnabled()
  })

  it('used: the card shows it is done, with Open, and no create button', async () => {
    const message = 'Đề xuất này đã lập phiếu PX-DEMO-90 trước đó; phiếu nay đã hủy.'
    statusMock.mockResolvedValue(
      status('used', message, {
        entity: 'stock_doc', id: 90, code: 'PX-DEMO-90', url: '/inventory/docs/90',
        confirm_block: null, save_warnings: [], already_done: true, message,
      }),
    )
    build(offer(stockDraft))
    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phiếu' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Lập phiếu nháp/ })).not.toBeInTheDocument()
  })

  it('used without a document link: only the server sentence, no button to write again', async () => {
    statusMock.mockResolvedValue(status('used', 'Đề xuất này đã dùng rồi, không ghi thêm.', { already_done: true, message: 'x' }))
    build(offer(stockDraft))
    expect(await screen.findByText('Đề xuất này đã dùng rồi, không ghi thêm.')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Lập phiếu nháp/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Mở phiếu' })).not.toBeInTheDocument()
  })

  it('changed: summary, server sentence, Open and Skip, no confirm button', async () => {
    const message = 'Đề xuất này đã dùng rồi, hoặc phiếu đã đổi sau lúc đề xuất.'
    statusMock.mockResolvedValue(status('changed', message))
    const { onDismiss } = build(offer(update))
    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(screen.getByText('Đi kho → Đi cảng')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phiếu' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xác nhận/ })).not.toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /Bỏ qua/ }))
    expect(onDismiss).toHaveBeenCalledTimes(1)
  })

  it('expired: no main button, and no Open when the card has no link', async () => {
    const message = 'Đề xuất đã quá 15 phút nên không bấm được nữa.'
    statusMock.mockResolvedValue(status('expired', message))
    build(offer(stockDraft))
    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Lập phiếu nháp/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Mở phiếu' })).not.toBeInTheDocument()
  })

  it('status error on a document card: the normal card, the server still checks on click', async () => {
    statusMock.mockRejectedValue(new Error('Network Error'))
    build(offer(stockDraft))
    expect(await screen.findByRole('button', { name: /Lập phiếu nháp/ })).toBeEnabled()
  })

  it('status error on the account setup card: no Confirm button, says to reload', async () => {
    statusMock.mockRejectedValue(new Error('Network Error'))
    build(offer(account))
    expect(await screen.findByText(STATUS_UNCHECKED)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Xác nhận/ })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phân quyền' })).toBeInTheDocument()
  })

  it('used on the account setup card: says the account is already as proposed, no Confirm', async () => {
    statusMock.mockResolvedValue(
      status('used', 'Tài khoản đã đúng như đề xuất.', {
        target_label: 'NV001', roles: ['Nhân viên thu mua'], updated: [], url: account.url, already_done: true,
      }),
    )
    build(offer(account))
    expect(await screen.findByText('Tài khoản NV001 đã đúng như đề xuất, không ghi thêm.')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Xác nhận/ })).not.toBeInTheDocument()
  })

  it('a live card does not ask for its status', async () => {
    build(offer(stockDraft, false))
    expect(await screen.findByRole('button', { name: /Lập phiếu nháp/ })).toBeEnabled()
    expect(statusMock).not.toHaveBeenCalled()
  })
})
