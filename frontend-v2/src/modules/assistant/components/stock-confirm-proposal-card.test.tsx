import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { assistantApi } from '../api/assistant-api'
import type { ConfirmStockPostResult, StockConfirmProposal } from '../types/assistant'
import { clearProposalResults } from '../utils/proposal-results'
import { StockConfirmProposalCard } from './stock-confirm-proposal-card'

/**
 * Thẻ Xác nhận vào sổ (bao-CR-810, plan 261223 công cụ AI Kho mục 15.1).
 *
 * Chỗ dễ lủng:
 * - Cảnh báo bước xem trước phải thấy được TRƯỚC khi bấm (đứng trên nút).
 * - Bảng tồn trước / thay đổi / sau đọc số chuỗi thập phân; thiếu số không được hiện NaN.
 * - 409: phiếu vẫn Nháp, gỡ nút, bảo hỏi lại Trợ lý. Lỗi mạng: còn bấm lại được (máy chủ không ghi đôi).
 */

vi.mock('../api/assistant-api', () => ({
  assistantApi: { confirmStockPost: vi.fn() },
}))

const confirmMock = vi.mocked(assistantApi.confirmStockPost)

const proposal: StockConfirmProposal = {
  kind: 'stock_confirm_proposal',
  entity: 'stock_doc',
  entity_label: 'phiếu kho',
  id: 9,
  code: 'PX-NHAP-9',
  url: '/inventory/docs/9',
  summary: [{ label: 'Kho', value: 'Kho DEMO' }],
  lines: [
    { line_no: 1, product_code: 'DEMO-01', warehouse: 'Kho DEMO', qty_before: '10', qty_change: '-4.5', qty_after: '5.5' },
    { line_no: 2, product_code: 'DEMO-02', warehouse: 'Kho DEMO', qty_before: '0', qty_change: '1200', qty_after: '1200' },
    { line_no: 3, product_code: 'DEMO-03', warehouse: 'Kho DEMO', qty_before: null, qty_change: null, qty_after: null },
  ],
  warnings: ['DEMO-01 xuống dưới mức tối thiểu'],
  note: 'Xuất cho xưởng',
  confirm_token: 'tok',
}

const result: ConfirmStockPostResult = {
  entity: 'stock_doc',
  entity_label: 'phiếu kho',
  id: 9,
  code: 'PX0009',
  posted: true,
  url: '/inventory/docs/9',
  message: 'Đã xác nhận phiếu kho PX0009 vào sổ',
  note: 'Phiếu đã tách theo kho con.',
}

function build(onDismiss = vi.fn()) {
  const view = render(
    <MemoryRouter>
      <StockConfirmProposalCard proposal={proposal} onDismiss={onDismiss} />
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

describe('StockConfirmProposalCard', () => {
  it('shows the stock before and after, the note and the warnings above the button', () => {
    build()

    expect(screen.getByText('Đề xuất xác nhận phiếu kho PX-NHAP-9 vào sổ')).toBeInTheDocument()
    expect(screen.getByText('Xuất cho xưởng')).toBeInTheDocument()
    const table = screen.getByRole('table', { name: 'Tồn trước và sau khi xác nhận' })
    const rows = within(table).getAllByRole('row')
    expect(rows[1]).toHaveTextContent('DEMO-01')
    expect(rows[1]).toHaveTextContent('-4,5')
    expect(rows[1]).toHaveTextContent('5,5')
    expect(rows[2]).toHaveTextContent('+1.200')
    expect(rows[3]).not.toHaveTextContent('NaN')
    const warnings = screen.getByRole('list', { name: 'Cảnh báo trước khi xác nhận' })
    expect(warnings).toHaveTextContent('DEMO-01 xuống dưới mức tối thiểu')
    //  Cảnh báo đứng trước nút trong thứ tự đọc.
    const button = screen.getByRole('button', { name: /Xác nhận vào sổ/ })
    expect(warnings.compareDocumentPosition(button) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    expect(screen.getByText(/Phiếu chưa vào sổ, tồn chưa đổi/)).toBeInTheDocument()
  })

  it('posts once on a double click and shows the result with the extra note', async () => {
    let resolve!: (value: ConfirmStockPostResult) => void
    confirmMock.mockReturnValue(new Promise((r) => (resolve = r)))
    build()

    await userEvent.dblClick(screen.getByRole('button', { name: /Xác nhận vào sổ/ }))
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(confirmMock).toHaveBeenCalledWith('tok')
    resolve(result)

    expect(await screen.findByText(result.message)).toBeInTheDocument()
    expect(screen.getByText('Phiếu đã tách theo kho con.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Mở phiếu' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xác nhận vào sổ/ })).not.toBeInTheDocument()
  })

  it('a 409 says the document stays a draft, asks to ask again and removes the button', async () => {
    confirmMock.mockRejectedValue(httpError(409, 'Tồn đã đổi từ lúc đề xuất'))
    build()

    await userEvent.click(screen.getByRole('button', { name: /Xác nhận vào sổ/ }))

    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Tồn đã đổi từ lúc đề xuất')
    expect(alert).toHaveTextContent('Phiếu vẫn ở trạng thái Nháp')
    expect(alert).toHaveTextContent('Hỏi lại Trợ lý')
    expect(screen.queryByRole('button', { name: /Xác nhận vào sổ/ })).not.toBeInTheDocument()
  })

  it('a 404 shows the server sentence and removes the button', async () => {
    confirmMock.mockRejectedValue(httpError(404, 'Phiếu không còn ở trạng thái Nháp'))
    build()

    await userEvent.click(screen.getByRole('button', { name: /Xác nhận vào sổ/ }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Phiếu không còn ở trạng thái Nháp')
    expect(screen.queryByRole('button', { name: /Xác nhận vào sổ/ })).not.toBeInTheDocument()
  })

  it('a network failure keeps the button so the user can try again', async () => {
    confirmMock.mockRejectedValueOnce(new Error('Network Error')).mockResolvedValueOnce(result)
    build()

    await userEvent.click(screen.getByRole('button', { name: /Xác nhận vào sổ/ }))
    expect(await screen.findByRole('alert')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /Xác nhận vào sổ/ }))

    expect(await screen.findByText(result.message)).toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(2)
  })

  it('a rebuilt card shows the posted result instead of lighting the button again (N1 rà 24/12)', async () => {
    const user = userEvent.setup()
    confirmMock.mockResolvedValue(result)
    const first = build()
    await user.click(screen.getByRole('button', { name: /Xác nhận vào sổ/ }))
    await screen.findByText(result.message)
    first.unmount()

    build()

    expect(screen.getByText(result.message)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xác nhận vào sổ/ })).not.toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })
})
