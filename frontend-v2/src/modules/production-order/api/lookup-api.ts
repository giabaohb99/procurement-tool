import { apiGet } from '@/core/api'

import { getMockDb } from '../mock/mock-db'
import { isMock } from './data-source'

export interface LookupOption {
  id: number
  name: string
}

/**
 * Danh sách chọn của bộ lọc và form: nơi gia công, công ty, người phụ trách. Agent 5 chốt hai đường gọn
 * `meta/processors` (NCC có cờ nơi gia công còn dùng) và `meta/owners` (người đang phụ trách đơn).
 */
export async function listProcessors(): Promise<LookupOption[]> {
  if (isMock('order')) return getMockDb().processors
  const data = await apiGet<{ id: number; code: string; name: string }[]>('/api/production-orders/meta/processors')
  return data.map(({ id, name }) => ({ id, name }))
}

/**
 * Công ty người xem lập đơn được (phạm vi `production_order.create`, plan điều 34): đúng điều kiện máy chủ kiểm khi lưu,
 * nên ô chọn không đưa ra công ty mà lưu sẽ bị chặn.
 */
export async function listCompanies(): Promise<LookupOption[]> {
  if (isMock('order')) return getMockDb().companies
  return apiGet<LookupOption[]>('/api/production-orders/meta/companies')
}

/** Người đang phụ trách đơn, cho bộ lọc danh sách. */
export async function listOrderOwners(): Promise<LookupOption[]> {
  if (isMock('order')) return getMockDb().users.filter((u) => u.id === 2 || u.id === 3)
  return apiGet<LookupOption[]>('/api/production-orders/meta/owners')
}
