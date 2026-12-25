import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { assistantApi } from '../api/assistant-api'
import type { ConfirmProductDraftResult, ProductBatchProposal, ProductBatchRow } from '../types/assistant'
import { clearProposalResults } from '../utils/proposal-results'
import { pickUpdateOffer } from '../utils/reply-offers'
import { ReplyOffers } from './reply-offers'

/** Bảng nhiều mã (duoc-CR-904): chỉ tạo dòng được tick, hỏng một dòng không mất phần đã tạo, bấm đúp không tạo hai lần. */
vi.mock('../api/assistant-api', () => ({ assistantApi: { confirmProductDraft: vi.fn() } }))
const confirmMock = vi.mocked(assistantApi.confirmProductDraft)

function makeRow(line: number, more: Partial<ProductBatchRow> = {}): ProductBatchRow {
  return {
    line, code: `NAP000${line}`, name: `Nắp ${line}`, item_group: 'Nắp', unit: 'Cái', details: ['Cổ chai: 43'],
    warnings: [], problem: '', confirm_token: `token-${line}`, ...more,
  }
}

function makeResult(token: string): ConfirmProductDraftResult {
  const line = token.split('-')[1]
  return { entity: 'product', id: Number(line), code: `NAP000${line}`, url: `/production/products/${line}`, save_warnings: [], message: 'ok' }
}

const rows = [makeRow(1), makeRow(2), makeRow(3, { code: '', problem: 'Chưa có phân loại', confirm_token: '' })]

function build(shown: ProductBatchRow[] = rows, notes: string[] = []) {
  const proposal: ProductBatchProposal = {
    kind: 'product_batch_proposal', entity: 'product', entity_label: 'mã sản phẩm', title: '2 mã', rows: shown, notes, confirm_token: 'token-1',
  }
  const update = pickUpdateOffer({
    conversation_id: 1,
    tool_calls: [{ name: 'draft_product_batch', args: {}, rows: 1, proposal }],
  } as unknown as Parameters<typeof pickUpdateOffer>[0])
  return render(
    <MemoryRouter>
      <ReplyOffers draft={null} file={null} update={update} onDismissUpdate={vi.fn()} conversationId={1} busy={false} />
    </MemoryRouter>,
  )
}

function httpError(status: number, message: string) {
  return Object.assign(new Error('failed'), { isAxiosError: true, response: { status, data: { success: false, error: { code: 'X', message } } } })
}

beforeEach(() => {
  confirmMock.mockReset()
  confirmMock.mockImplementation((token) => Promise.resolve(makeResult(token)))
  clearProposalResults()
})

describe('ProductBatchProposalCard', () => {
  it('creates only the ticked rows', async () => {
    build()
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn dòng 2' }))
    await userEvent.click(screen.getByRole('button', { name: 'Tạo 1 mã' }))
    expect(await screen.findByText('Đã tạo 1/3 mã')).toBeInTheDocument()
    expect(confirmMock.mock.calls).toEqual([['token-1']])
  })

  it('keeps an incomplete row visible with its question but never lets it be ticked', async () => {
    build()
    expect(screen.getByText('Chưa có phân loại')).toBeInTheDocument()
    expect(screen.getByRole('checkbox', { name: 'Chọn dòng 3' })).toBeDisabled()
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn tất cả' }))
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn tất cả' }))
    expect(screen.getByRole('button', { name: 'Tạo 2 mã' })).toBeEnabled()
  })

  it('does not tick a possible duplicate by default', () => {
    build([makeRow(1), makeRow(2, { warnings: ['Đã có mã cùng tên: NAP0100'] })])
    expect(screen.getByRole('checkbox', { name: 'Chọn dòng 2' })).not.toBeChecked()
    expect(screen.getByRole('button', { name: 'Tạo 1 mã' })).toBeInTheDocument()
  })

  it('sends each row once on a double click and remembers the result after the bubble reopens', async () => {
    const view = build()
    await userEvent.dblClick(screen.getByRole('button', { name: 'Tạo 2 mã' }))
    expect(await screen.findByText('Đã tạo 2/3 mã')).toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(2)
    view.unmount()
    build()
    expect(screen.getAllByRole('button', { name: 'Mở mã' })).toHaveLength(2)
    expect(screen.queryByRole('button', { name: /^Tạo/ })).not.toBeInTheDocument()
  })

  it('carries on with the next row when the server refuses one', async () => {
    confirmMock.mockImplementationOnce(() => Promise.reject(httpError(400, 'Mã NAP0001 đã có')))
    build()
    await userEvent.click(screen.getByRole('button', { name: 'Tạo 2 mã' }))
    expect(await screen.findByText('Đã tạo 1/3 mã')).toBeInTheDocument()
    const list = within(screen.getByRole('list', { name: 'Các mã sắp tạo' }))
    expect(list.getByText('Mã NAP0001 đã có')).toBeInTheDocument()
    expect(list.getByRole('checkbox', { name: 'Chọn dòng 1' })).toBeDisabled()
  })

  it('stops at a network error and the retry only sends what is left', async () => {
    confirmMock.mockImplementationOnce((token) => Promise.resolve(makeResult(token))).mockImplementationOnce(() => Promise.reject(new Error('Network Error')))
    build([makeRow(1), makeRow(2), makeRow(4)])
    await userEvent.click(screen.getByRole('button', { name: 'Tạo 3 mã' }))
    expect(await screen.findByText(/Mất kết nối/)).toBeInTheDocument()
    expect(confirmMock).toHaveBeenCalledTimes(2)
    await userEvent.click(await screen.findByRole('button', { name: 'Tạo 2 mã' }))
    await waitFor(() => expect(screen.getByText('Đã tạo 3/3 mã')).toBeInTheDocument())
    expect(confirmMock.mock.calls.map(([token]) => token)).toEqual(['token-1', 'token-2', 'token-2', 'token-4'])
  })

  it('shows that the list was only partly read', () => {
    build(rows, ['Danh sách có 80 mã, lượt này mới soạn 50 mã đầu.'])
    expect(screen.getByRole('list', { name: 'Lưu ý của danh sách' })).toHaveTextContent('80 mã')
  })
})
