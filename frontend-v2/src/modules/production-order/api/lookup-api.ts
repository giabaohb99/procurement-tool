import { apiGet } from '@/core/api'

import { getMockDb } from '../mock/mock-db'
import { isMock } from './data-source'

export interface LookupOption {
  id: number
  name: string
}

interface Paged<T> {
  items: T[]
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

export async function listCompanies(): Promise<LookupOption[]> {
  if (isMock('order')) return getMockDb().companies
  const data = await apiGet<Paged<{ id: number; name: string }>>('/api/companies', { params: { page: 1, page_size: 200 } })
  return data.items.map(({ id, name }) => ({ id, name }))
}

/** Người đang phụ trách đơn, cho bộ lọc danh sách. */
export async function listOrderOwners(): Promise<LookupOption[]> {
  if (isMock('order')) return getMockDb().users.filter((u) => u.id === 2 || u.id === 3)
  return apiGet<LookupOption[]>('/api/production-orders/meta/owners')
}
