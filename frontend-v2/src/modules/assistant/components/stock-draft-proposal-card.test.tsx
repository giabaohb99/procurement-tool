import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { assistantApi } from '../api/assistant-api'
import type { ConfirmStockDraftResult, StockDraftProposal } from '../types/assistant'
import { clearProposalResults } from '../utils/proposal-results'
import { StockDraftProposalCard } from './stock-draft-proposal-card'

/**
 * Thẻ Lập phiếu nháp (bao-CR-810, plan 261223 công cụ AI Kho mục 15.1).
 *
 * Chỗ dễ lủng:
 * - Bấm đúp trên một thẻ chỉ gọi một lần; thẻ dựng lại (đóng mở bong bóng) phải nhớ đã lập, không sáng nút (R1 rà 24/12).
 * - Máy chủ chốt dùng một lần: mã ký dùng lại trả phiếu cũ kèm `already_done`.
 * - Lỗi (400 kho đã đổi / mã hết hạn, 403 mất quyền): không cho bấm lại, bảo hỏi lại Trợ lý.
 * - Kết quả không bao giờ nói đã nhập / đã xuất: phiếu mới ở Nháp.
 */

vi.mock('../api/assistant-api', () => ({
  assistantApi: { confirmStockDraft: vi.fn() },
}))

const confirmMock = vi.mocked(assistantApi.confirmStockDraft)

const proposal: StockDraftProposal = {
  kind: 'stock_draft_proposal',
  entity: 'stock_doc',
  entity_label: 'phiếu kho',
  title: 'Phiếu xuất',
  summary: [
    { label: 'Kho', value: 'Kho DEMO' },
    { label: 'Dòng 1', value: 'DEMO-01 x 5 Cái' },
    { label: 'Đối tác', value: '' },
  ],
  warnings: ['Tồn DEMO-01 chỉ còn 3 Cái'],
  assumptions: ['Lập cho công ty của người hỏi'],
  confirm_token: 'tok',
}

const result: ConfirmStockDraftResult = {
  entity: 'stock_doc',
  id: 41,
  code: 'PX-NHAP-41',
  url: '/inventory/docs/41',
  confirm_block: 'Người lập không tự xác nhận phiếu này.',
  save_warnings: ['Xuất quá tồn'],
  message: 'Đã lập phiếu kho PX-NHAP-41 ở trạng thái Nháp, tồn chưa đổi',
}

function build(onDismiss = vi.fn()) {
  const view = render(
    <MemoryRouter>
      <StockDraftProposalCard proposal={proposal} onDismiss={onDismiss} />
    </MemoryRouter>,
  )
  return { onDismiss, unmount: view.unmount }
}

function httpError(status: number, message: string) {
  return Object.assign(new Error(`Request failed with status code ${status}`), {
    isAxiosError: true,
    response: { status, data: { success: false, error: { code: 'X', message }, detail: message } },
  })
}

beforeEach(() => {
  confirmMock.mockReset()
  clearProposalResults()
})

describe('StockDraftProposalCard', () => {
  it('shows the title, summary, warnings and assumptions, saying nothing is created yet', () => {
    build()

    expect(screen.getByText('Đề xuất lập Phiếu xuất')).toBeInTheDocument()
    expect(screen.getByText('Kho DEMO')).toBeInTheDocument()
    expect(screen.queryByText('Đối tác:')).not.toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'Cảnh báo của phiếu' })).toHaveTextContent('Tồn DEMO-01 chỉ còn 3 Cái')
    expect(screen.getByText('Lập cho công ty của người hỏi')).toBeInTheDocument()
    expect(screen.getByText(/Phiếu chưa được lập/)).toBeInTheDocument()
    //  Cảnh báo không chặn nút.
    expect(screen.getByRole('button', { name: /Lập phiếu nháp/ })).toBeEnabled()
  })

  it('creates one draft on a double click and then removes the button', async () => {
    let resolve!: (value: ConfirmStockDraftResult) => void
    confirmMock.mockReturnValue(new Promise((r) => (resolve = r)))
    build()

    const button = screen.getByRole('button', { name: /Lập phiếu nháp/ })
    await userEvent.dblClick(button)
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(confirmMock).toHaveBeenCalledWith('tok')
    resolve(result)

    expect(await screen.findByText(result.message)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Lập phiếu nháp/ })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phiếu' })).toBeInTheDocument()
    expect(screen.getByText('Người lập không tự xác nhận phiếu này.')).toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'Cảnh báo khi lưu phiếu' })).toHaveTextContent('Xuất quá tồn')
    expect(screen.queryByText(/đã xuất|đã nhập/i)).not.toBeInTheDocument()
  })

  it('a 400 shows the server sentence, asks to ask again and cannot be clicked again', async () => {
    confirmMock.mockRejectedValue(httpError(400, 'Kho DEMO đã ngừng dùng'))
    build()

    await userEvent.click(screen.getByRole('button', { name: /Lập phiếu nháp/ }))

    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Kho DEMO đã ngừng dùng')
    expect(alert).toHaveTextContent('Hỏi lại Trợ lý')
    expect(screen.queryByRole('button', { name: /Lập phiếu nháp/ })).not.toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })

  //  L4-4 kiểm lượt 4: máy chủ chốt dùng một lần (5709556ac), lỗi mạng thì cho bấm lại ngay, câu báo tiếng Việt.
  it('a network failure keeps the button with a plain Vietnamese sentence, and a retry makes the draft', async () => {
    confirmMock.mockRejectedValueOnce(new Error('Network Error')).mockResolvedValueOnce(result)
    build()

    await userEvent.click(screen.getByRole('button', { name: /Lập phiếu nháp/ }))

    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Mất kết nối tới máy chủ')
    expect(alert).not.toHaveTextContent('Network Error')
    expect(alert).not.toHaveTextContent('Hỏi lại Trợ lý')
    await userEvent.click(screen.getByRole('button', { name: /Lập phiếu nháp/ }))

    expect(await screen.findByText(result.message)).toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(2)
  })

  it('skip calls onDismiss without creating anything', async () => {
    const { onDismiss } = build()
    await userEvent.click(screen.getByRole('button', { name: /Bỏ qua/ }))
    expect(onDismiss).toHaveBeenCalledTimes(1)
    expect(confirmMock).not.toHaveBeenCalled()
  })

  it('a rebuilt card (bubble closed and opened) shows the draft already made, with no button to make another', async () => {
    const user = userEvent.setup()
    confirmMock.mockResolvedValue(result)
    const first = build()
    await user.click(screen.getByRole('button', { name: 'Lập phiếu nháp' }))
    await screen.findByText(result.message)
    first.unmount()

    build()

    expect(screen.getByText(result.message)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phiếu' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lập phiếu nháp' })).not.toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })

  it('a token used before (another tab) shows the draft the server returns as already done, not an error', async () => {
    const user = userEvent.setup()
    const message = 'Đề xuất này đã lập phiếu PX-NHAP-41 trước đó, không lập thêm.'
    confirmMock.mockResolvedValue({ ...result, already_done: true, message })
    build()

    await user.click(screen.getByRole('button', { name: 'Lập phiếu nháp' }))

    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phiếu' })).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })
})
