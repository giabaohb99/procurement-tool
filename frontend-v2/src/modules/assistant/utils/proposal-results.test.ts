import { beforeEach, describe, expect, it } from 'vitest'

import { clearProposalResults, isRebuildableKind, recallProposalResult, rememberProposalResult } from './proposal-results'

/**
 * Bộ nhớ kết quả thẻ đề xuất trong phiên của tab (R1 rà 24/12) và cửa lọc loại thẻ được dựng lại từ máy chủ (plan 261225 thẻ còn sau
 * khi tải lại, mục 4.4).
 */

beforeEach(() => {
  clearProposalResults()
})

describe('proposal results', () => {
  it.each([
    'stock_draft_proposal',
    'stock_confirm_proposal',
    'update_proposal',
    'approval_proposal',
    'account_setup_proposal',
    'product_draft_proposal',
    'master_data_proposal',
    'product_batch_proposal',
  ])('rebuilds the %s card from the server', (kind) => {
    expect(isRebuildableKind(kind)).toBe(true)
  })

  it('does not rebuild an unknown card', () => {
    expect(isRebuildableKind('something_new')).toBe(false)
  })

  it('remembers the result by token so a rebuilt card shows it', () => {
    expect(recallProposalResult('tok-1')).toBeNull()
    const result = { id: 41, code: 'PX-NHAP-41' }
    expect(rememberProposalResult('tok-1', result)).toBe(result)
    expect(recallProposalResult('tok-1')).toEqual(result)
  })

  it('clear empties the store', () => {
    rememberProposalResult('tok-1', { id: 1 })
    clearProposalResults()
    expect(recallProposalResult('tok-1')).toBeNull()
  })
})
