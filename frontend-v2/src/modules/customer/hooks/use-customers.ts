import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { customerApi } from '../api/customer-api'

export function useCustomer(id: number, enabled = true) {
  return useQuery({
    queryKey: queryKeys.crm.customer(id),
    queryFn: () => customerApi.get(id),
    enabled: enabled && id > 0,
  })
}

/** Ô chọn khách trên đơn hàng — tìm ở máy chủ, giữ kết quả cũ trong lúc gõ cho ô khỏi nháy rỗng. */
export function useCustomerOptions(search: string, enabled = true) {
  return useQuery({
    queryKey: queryKeys.crm.customerOptions(search),
    queryFn: () => customerApi.options(search),
    enabled,
    staleTime: 60_000,
    placeholderData: keepPreviousData,
  })
}

/** Tab Đơn hàng trên trang khách — chỉ gọi khi tab đang mở và người xem đọc được đơn hàng. */
export function useCustomerOrders(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.crm.customerOrders(id),
    queryFn: () => customerApi.orders(id),
    enabled: enabled && id > 0,
  })
}
