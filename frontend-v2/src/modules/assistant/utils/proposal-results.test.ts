import { beforeEach, describe, expect, it } from 'vitest'

import type { StockDraftProposal } from '../types/assistant'
import {
  clearProposalResults,
  recallConversationOffer,
  recallProposalResult,
  rememberConversationOffer,
  rememberProposalResult,
} from './proposal-results'
import type { UpdateOffer } from './reply-offers'

/**
 * Bộ nhớ thẻ đề xuất trong phiên của tab (R1 rà 24/12, L4-6 kiểm lượt 4): bong bóng chat và trang /assistant cùng đọc, nên lập
 * phiếu ở bong bóng rồi mở hội thoại đó ở trang vẫn thấy thẻ ở trạng thái đã dùng.
 */

const proposal: StockDraftProposal = {
  kind: 'stock_draft_proposal',
  entity: 'stock_doc',
  entity_label: 'phiếu kho',
  title: 'Phiếu xuất',
  summary: [],
  warnings: [],
  assumptions: [],
  confirm_token: 'tok-1',
}

const offer: UpdateOffer = { conversationId: 15, proposal }

beforeEach(() => {
  clearProposalResults()
})

describe('proposal results', () => {
  it('keeps the latest card of each conversation, and a turn without a card or a skip removes it', () => {
    expect(rememberConversationOffer(15, offer)).toBe(offer)
    expect(recallConversationOffer(15)).toBe(offer)
    expect(recallConversationOffer(16)).toBeNull()
    //  Hội thoại mới chưa có id (0) không bao giờ có thẻ nhớ.
    expect(recallConversationOffer(0)).toBeNull()

    expect(rememberConversationOffer(15, null)).toBeNull()
    expect(recallConversationOffer(15)).toBeNull()
  })

  //  R1 rà gộp 25/12: thẻ duyệt, sửa phiếu, lập bộ tài khoản không nhớ kết quả; dựng lại là nút sáng và bấm được lần hai.
  it.each(['product_draft_proposal', 'master_data_proposal', 'product_batch_proposal'])('rebuilds the one-time %s card', (kind) => {
    const card = { conversationId: 16, proposal: { ...proposal, kind } } as unknown as UpdateOffer
    rememberConversationOffer(16, card)
    expect(recallConversationOffer(16)).toBe(card)
  })

  it('only remembers one-time cards; other cards still show live but are not rebuilt', () => {
    const approval = { conversationId: 15, proposal: { ...proposal, kind: 'approval_proposal' } } as unknown as UpdateOffer
    expect(rememberConversationOffer(15, offer)).toBe(offer)
    expect(rememberConversationOffer(15, approval)).toBe(approval)
    expect(recallConversationOffer(15)).toBeNull()
  })

  it('remembers the result by token so a rebuilt card shows it', () => {
    expect(recallProposalResult('tok-1')).toBeNull()
    const result = { id: 41, code: 'PX-NHAP-41' }
    expect(rememberProposalResult('tok-1', result)).toBe(result)
    expect(recallProposalResult('tok-1')).toEqual(result)
  })

  it('clear empties both stores', () => {
    rememberConversationOffer(15, offer)
    rememberProposalResult('tok-1', { id: 1 })
    clearProposalResults()
    expect(recallConversationOffer(15)).toBeNull()
    expect(recallProposalResult('tok-1')).toBeNull()
  })
})
