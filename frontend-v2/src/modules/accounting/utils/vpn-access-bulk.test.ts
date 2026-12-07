import { describe, expect, it } from 'vitest'

import type { VpnAccessBulkError, VpnAccessBulkResult } from '../types/vpn'
import { getOutOfScopeErrors, summarizeVpnBulkResult } from './vpn-access-bulk'

const result = (over: Partial<VpnAccessBulkResult>): VpnAccessBulkResult => ({
  total: 0,
  applied: 0,
  rejected: 0,
  failed: 0,
  unchanged: 0,
  not_found: 0,
  errors: [],
  ...over,
})

const err = (i: number, over: Partial<VpnAccessBulkError> = {}): VpnAccessBulkError => ({
  remote_user_id: i,
  server_id: 1,
  person: `Người ${i}`,
  employee_code: `NV${i}`,
  server: 'MISA 1433',
  status: 'rejected',
  code: 'out_of_scope_grant',
  message: 'Ngoài phạm vi máy chủ',
  ...over,
})

describe('summarizeVpnBulkResult', () => {
  it('is green and only counts when every pair went through', () => {
    expect(summarizeVpnBulkResult(result({ total: 4, applied: 3, unchanged: 1 }), true)).toEqual({
      tone: 'success',
      message: 'Đã cấp 3 ô · 1 ô vốn đã có quyền',
    })
  })

  it('names at most three failed pairs with webvpn reason and folds the rest', () => {
    const errors = [err(1), err(2), err(3), err(4), err(5, { status: 'failed', code: '', message: '' })]
    const out = summarizeVpnBulkResult(result({ applied: 2, rejected: 4, failed: 1, errors }), true)
    expect(out.tone).toBe('warning')
    expect(out.message).toContain('Người 1 — MISA 1433: Ngoài phạm vi máy chủ')
    expect(out.message).toContain('Người 3 — MISA 1433')
    expect(out.message).not.toContain('Người 4 —')
    expect(out.message).toContain('và 2 ô khác')
  })

  it('is red when nothing applied but something broke; revoking reads "Đã thu"', () => {
    const out = summarizeVpnBulkResult(result({ failed: 2, errors: [err(1, { status: 'failed', message: '' })] }), false)
    expect(out.tone).toBe('error')
    expect(out.message.startsWith('Đã thu 0 ô')).toBe(true)
    expect(out.message).toContain('lỗi không rõ')
  })

  it('stays green on an all-unchanged or all-skipped run (pressing twice is not an error)', () => {
    expect(summarizeVpnBulkResult(result({ unchanged: 6, not_found: 2 }), false).tone).toBe('success')
  })
})

describe('getOutOfScopeErrors', () => {
  it('keeps only rejected pairs with the out-of-scope code, not failed or other rejections', () => {
    const errors = [err(1), err(2, { code: 'not_found' }), err(3, { status: 'failed' })]
    expect(getOutOfScopeErrors(result({ errors })).map((e) => e.remote_user_id)).toEqual([1])
  })
})
