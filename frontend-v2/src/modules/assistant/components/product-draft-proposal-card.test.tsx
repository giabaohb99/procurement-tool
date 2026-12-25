import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { assistantApi } from '../api/assistant-api'
import type { ConfirmProductDraftResult, MasterDataProposal, ProductDraftProposal } from '../types/assistant'
import { clearProposalResults } from '../utils/proposal-results'
import { pickUpdateOffer } from '../utils/reply-offers'
import { ReplyOffers } from './reply-offers'

/** Thẻ Tạo mã (duoc-CR-902): bấm đúp không ra hai mã, thẻ dựng lại phải nhớ đã tạo, lỗi máy chủ thì gỡ nút. */
vi.mock('../api/assistant-api', () => ({ assistantApi: { confirmProductDraft: vi.fn() } }))
const confirmMock = vi.mocked(assistantApi.confirmProductDraft)

const proposal: ProductDraftProposal = {
  kind: 'product_draft_proposal',
  entity: 'product',
  entity_label: 'mã sản phẩm',
  title: 'NAP0190',
  summary: [{ label: 'Tên hàng', value: 'Nắp DEMO' }, { label: 'Mã vạch', value: '' }],
  warnings: ['Đã có mã cùng tên: NAP0001'],
  assumptions: ['Đơn vị Cái: theo các mã cùng phân loại'],
  confirm_token: 'tok',
}
const result: ConfirmProductDraftResult = {
  entity: 'product', id: 7, code: 'NAP0190', url: '/production/products/7', save_warnings: [], message: 'Đã tạo mã NAP0190',
}

function build(onDismissUpdate = vi.fn(), shown: ProductDraftProposal | MasterDataProposal = proposal, tool = 'draft_product') {
  const update = pickUpdateOffer({
    conversation_id: 1,
    tool_calls: [{ name: tool, args: {}, rows: 1, proposal: shown }],
  } as unknown as Parameters<typeof pickUpdateOffer>[0])
  const view = render(
    <MemoryRouter>
      <ReplyOffers draft={null} file={null} update={update} onDismissUpdate={onDismissUpdate} conversationId={1} busy={false} />
    </MemoryRouter>,
  )
  return { onDismissUpdate, unmount: view.unmount }
}

function httpError(status: number, message: string) {
  return Object.assign(new Error('failed'), { isAxiosError: true, response: { status, data: { success: false, error: { code: 'X', message } } } })
}

beforeEach(() => {
  confirmMock.mockReset()
  clearProposalResults()
})

describe('ProductDraftProposalCard', () => {
  it('shows what will be created and does not create anything until the button is pressed', () => {
    build()
    expect(screen.getByText('Đề xuất tạo mã NAP0190')).toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'Cảnh báo của mã' })).toHaveTextContent('NAP0001')
    expect(screen.queryByText('Mã vạch:')).not.toBeInTheDocument()
    expect(confirmMock).not.toHaveBeenCalled()
  })

  it('sends one request on a double click and still remembers the result after the bubble reopens', async () => {
    confirmMock.mockResolvedValue(result)
    const view = build()
    await userEvent.dblClick(screen.getByRole('button', { name: 'Tạo mã' }))
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(await screen.findByText('Đã tạo mã NAP0190')).toBeInTheDocument()
    view.unmount()
    build()
    expect(screen.getByRole('button', { name: 'Mở mã' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Tạo mã' })).not.toBeInTheDocument()
  })

  it('removes the button when the server refuses, for example the code was taken meanwhile', async () => {
    confirmMock.mockRejectedValue(httpError(400, 'Mã NAP0190 đã có'))
    build()
    await userEvent.click(screen.getByRole('button', { name: 'Tạo mã' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Mã NAP0190 đã có')
    expect(screen.queryByRole('button', { name: 'Tạo mã' })).not.toBeInTheDocument()
  })

  it('keeps the button after a network error and says the retry is safe', async () => {
    confirmMock.mockRejectedValueOnce(new Error('Network Error')).mockResolvedValueOnce(result)
    build()
    await userEvent.click(screen.getByRole('button', { name: 'Tạo mã' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('không bị ghi hai lần')
    await userEvent.click(screen.getByRole('button', { name: 'Tạo mã' }))
    expect(await screen.findByText('Đã tạo mã NAP0190')).toBeInTheDocument()
  })

  it.each(['draft_product_update', 'draft_supplier', 'draft_legal_name', 'draft_unit', 'draft_item_group'])(
    'uses the wording sent by the server for %s',
    async (tool) => {
      confirmMock.mockResolvedValue({ ...result, message: 'Đã ghi xong' })
      const master: MasterDataProposal = {
        ...proposal, kind: 'master_data_proposal', entity: 'supplier', heading: 'Đề xuất tạo nhà cung cấp DEMO',
        confirm_label: 'Tạo nhà cung cấp', open_label: 'Mở xem', pending_note: 'Chưa ghi gì.',
      }
      build(vi.fn(), master, tool)
      expect(screen.getByText('Đề xuất tạo nhà cung cấp DEMO')).toBeInTheDocument()
      expect(screen.getByText('Chưa ghi gì.')).toBeInTheDocument()
      await userEvent.click(screen.getByRole('button', { name: 'Tạo nhà cung cấp' }))
      expect(await screen.findByRole('button', { name: 'Mở xem' })).toBeInTheDocument()
    },
  )

  it('tells which part was not saved', async () => {
    confirmMock.mockResolvedValue({ ...result, save_warnings: ['Thuộc tính chưa lưu được'] })
    build()
    await userEvent.click(screen.getByRole('button', { name: 'Tạo mã' }))
    expect(await screen.findByRole('list', { name: 'Phần chưa lưu được' })).toHaveTextContent('Thuộc tính chưa lưu được')
  })
})
