import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { queryKeys } from '@/shared/constants/query-keys'
import { assistantApi } from '../api/assistant-api'
import type { AssistantMessage, ConversationDetail, StockDraftProposal } from '../types/assistant'
import { pickRestoredOffers } from '../utils/reply-offers'
import { useDismissOffer } from './use-assistant'

/** Bỏ qua thẻ (plan 261225 mục 4.4): thẻ không hiện lại khi hội thoại nạp lại, tệp của cùng tin còn, gọi hỏng không báo lỗi. */

vi.mock('../api/assistant-api', () => ({
  assistantApi: { dismissOffers: vi.fn() },
}))

const dismissMock = vi.mocked(assistantApi.dismissOffers)

const proposal = {
  kind: 'stock_draft_proposal',
  entity: 'stock_doc',
  entity_label: 'phiếu kho',
  title: 'Phiếu xuất',
  summary: [],
  warnings: [],
  assumptions: [],
  confirm_token: 'tok',
} as StockDraftProposal
const file = { id: 3, filename: 'bao-cao.xlsx', size: 10, download_url: '/api/assistant/files/3' }

function message(id: number, offers: AssistantMessage['offers']): AssistantMessage {
  return {
    id,
    role: 2,
    role_name: 'assistant',
    content: 'x',
    attachments: [],
    provider: null,
    model: null,
    usage: { input_tokens: 0, output_tokens: 0, thinking_tokens: 0, cache_read_tokens: 0, cache_write_tokens: 0 },
    created_at: null,
    offers,
  }
}

function setup() {
  const client = new QueryClient()
  const detail: ConversationDetail = {
    id: 9, title: 't', provider: null, model: null, last_message_at: null, created_at: null,
    messages: [message(2, [{ name: 'draft_stock_doc', rows: 1, proposal }, { name: 'export_excel_file', rows: 1, file }])],
  }
  client.setQueryData(queryKeys.assistant.conversation(9), detail)
  const wrapper = ({ children }: { children: ReactNode }) => <QueryClientProvider client={client}>{children}</QueryClientProvider>
  const { result } = renderHook(() => useDismissOffer(), { wrapper })
  const cached = () => client.getQueryData<ConversationDetail>(queryKeys.assistant.conversation(9))
  return { dismiss: result.current, cached }
}

beforeEach(() => {
  dismissMock.mockReset()
})

describe('useDismissOffer', () => {
  it('drops the card from the cache at once, keeps the file, and tells the server', () => {
    dismissMock.mockResolvedValue(null)
    const { dismiss, cached } = setup()
    dismiss({ conversationId: 9, proposal, messageId: 2, restored: true })
    const restored = pickRestoredOffers(cached())
    expect(restored.update).toBeNull()
    expect(restored.file?.filename).toBe('bao-cao.xlsx')
    expect(dismissMock).toHaveBeenCalledWith(2)
  })

  it('uses the last loaded message when an old server gave no message id', () => {
    dismissMock.mockResolvedValue(null)
    const { dismiss } = setup()
    dismiss({ conversationId: 9, proposal })
    expect(dismissMock).toHaveBeenCalledWith(2)
  })

  it('swallows a failed call: the card stays hidden', async () => {
    dismissMock.mockRejectedValue(new Error('Network Error'))
    const { dismiss, cached } = setup()
    expect(() => dismiss({ conversationId: 9, proposal, messageId: 2 })).not.toThrow()
    await Promise.resolve()
    expect(pickRestoredOffers(cached()).update).toBeNull()
  })

  it('does nothing without an offer', () => {
    const { dismiss } = setup()
    dismiss(null)
    expect(dismissMock).not.toHaveBeenCalled()
  })
})
