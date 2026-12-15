import type { InternalAxiosRequestConfig } from 'axios'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { httpClient } from '@/core/api'
import { legalApi, listLegalDocumentsExpiring } from './legal-api'

/**
 * Bài kiểm TẦNG HTTP: không mock module `legal-api` mà thay bộ chuyển (adapter) của `httpClient` thật, rồi đọc URL và thân axios sẽ gửi.
 * Ghim những thứ mock cả module không thấy: cách axios dựng chuỗi truy vấn (`state` lặp), dấu phẩy của `item_role`, thân PUT, cờ `_silent`.
 */
const seen: InternalAxiosRequestConfig[] = []
const original = httpClient.defaults.adapter

beforeEach(() => {
  seen.length = 0
  httpClient.defaults.adapter = async (config) => {
    seen.push(config)
    return { data: { success: true, message: '', data: { items: [], total: 0 } }, status: 200, statusText: 'OK', headers: {}, config }
  }
})
afterEach(() => {
  httpClient.defaults.adapter = original
})

const uriOf = (config: InternalAxiosRequestConfig) => httpClient.getUri(config)

describe('legal-api over the real http client', () => {
  it('repeats state as state=soon&state=expired (no brackets, no commas) and keeps within_days, doc_type, page, size', async () => {
    await listLegalDocumentsExpiring({ within_days: 30, state: ['soon', 'expired'], doc_type: 1, only_in_business: false, page: 2, size: 200 })
    const uri = uriOf(seen[0])
    expect(uri).toContain('/api/legal-documents/expiring?')
    expect(uri).toContain('state=soon&state=expired')
    expect(uri).not.toContain('state[]')
    expect(uri).toContain('within_days=30')
    expect(uri).toContain('only_in_business=false')
    expect(uri).toContain('page=2')
    expect(uri).toContain('size=200')
  })

  it('omits undefined filters entirely (no within_days= with an empty value)', async () => {
    await listLegalDocumentsExpiring({ within_days: undefined, state: undefined, doc_type: undefined, only_in_business: undefined, page: 1, size: 20 })
    const uri = uriOf(seen[0])
    expect(uri).not.toContain('within_days')
    expect(uri).not.toContain('state')
    expect(uri).not.toContain('doc_type')
    expect(uri).toContain('page=1&size=20')
  })

  it('product list of a name asks for all six item roles as ONE trailing key and the name id', async () => {
    await legalApi.listProducts(5, { page: 1, page_size: 50 })
    const uri = uriOf(seen[0])
    expect(uri).toContain('legal_name_id=5')
    expect(uri).toContain('item_role=0,1,2,3,4,5')
  })

  it('link sends the exact PUT body for attach and for detach (legal_name_id null), silent so the box toasts once', async () => {
    await legalApi.linkProducts([3, 4], 9)
    await legalApi.linkProducts([3], null)
    expect(seen[0].method).toBe('put')
    expect(seen[0].url).toBe('/api/products/legal-name')
    expect(JSON.parse(seen[0].data)).toEqual({ product_ids: [3, 4], legal_name_id: 9 })
    expect(JSON.parse(seen[1].data)).toEqual({ product_ids: [3], legal_name_id: null })
    expect((seen[0] as { _silent?: boolean })._silent).toBe(true)
  })

  it('status change posts only legal_status and note', async () => {
    await legalApi.changeProductLegalStatus(7, 1, 'ghi chú')
    expect(seen[0].url).toBe('/api/products/7/status')
    expect(JSON.parse(seen[0].data)).toEqual({ legal_status: 1, note: 'ghi chú' })
  })

  it('renew posts replaces_id inside the body of POST /legal-records/{id}/documents', async () => {
    await legalApi.createDocument(10, { doc_type: 1, doc_no: 'X', valid_to: null, replaces_id: 7 })
    expect(seen[0].url).toBe('/api/legal-records/10/documents')
    expect(JSON.parse(seen[0].data)).toMatchObject({ replaces_id: 7, valid_to: null })
  })

  it('patch of a document keeps explicit null for a cleared date (JSON null, not a missing key)', async () => {
    await legalApi.updateDocument(3, { valid_to: null, is_perpetual: true })
    expect(JSON.parse(seen[0].data)).toEqual({ valid_to: null, is_perpetual: true })
  })
})
