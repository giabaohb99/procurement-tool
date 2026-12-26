import { apiGet, apiPatch } from '@/core/api'

import type { OrderPayables } from '../types/production-order'
import { isMock } from './data-source'
import { mockGetPayables, mockPatchLinePrice } from './production-payable-mock'

const BASE = '/api/production-orders'

/** Thẻ Công nợ nơi gia công (hợp đồng 8.1): bốn số, đơn giá từng dòng, khoản theo lần nhập, yêu cầu thanh toán. */
export async function getOrderPayables(id: number): Promise<OrderPayables> {
  if (isMock('payable')) return mockGetPayables(id)
  return apiGet<OrderPayables>(`${BASE}/${id}/payables`)
}

/** Ghi đơn giá gia công và thuế suất của một dòng; máy chủ tính lại khoản phải trả của các lần nhập đã có (điều 49). */
export async function patchLinePrice(
  id: number,
  lineId: number,
  input: { unit_price: string | null; vat_rate: string | null },
): Promise<{ warnings?: { code: string; message: string }[] }> {
  if (isMock('payable')) return mockPatchLinePrice(id, lineId, input)
  return apiPatch(`${BASE}/${id}/lines/${lineId}/price`, input)
}
