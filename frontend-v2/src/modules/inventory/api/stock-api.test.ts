import { describe, expect, it } from 'vitest'

import { readBlockedResult } from './stock-api'

describe('readBlockedResult', () => {
  it('reads the error list of a stock_doc_blocked response', () => {
    const error = {
      response: {
        data: {
          success: false,
          error: {
            code: 'stock_doc_blocked',
            message: 'Không đủ hàng',
            details: { errors: [{ rule: 'r5', level: 'error', message: 'Không đủ hàng' }], warnings: [], lines: [] },
          },
        },
      },
    }
    expect(readBlockedResult(error)?.errors).toHaveLength(1)
  })

  it('tolerates a blocked response without details', () => {
    const error = { response: { data: { error: { code: 'stock_doc_blocked', message: 'x' } } } }
    expect(readBlockedResult(error)).toEqual({ posted: false, errors: [], warnings: [], lines: [] })
  })

  it('returns null for any other failure so the caller shows the generic message', () => {
    expect(readBlockedResult({ response: { data: { error: { code: 'forbidden', message: 'x' } } } })).toBeNull()
    expect(readBlockedResult(new Error('network'))).toBeNull()
    expect(readBlockedResult(null)).toBeNull()
  })
})
