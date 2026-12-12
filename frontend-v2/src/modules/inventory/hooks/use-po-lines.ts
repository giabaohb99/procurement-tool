import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { poLinesApi, type PoLineQuery } from '../api/po-lines-api'

/** Dòng ĐMH của công ty phiếu cho ô chọn *Theo ĐMH*. Chưa chọn công ty thì tắt (máy chủ trả 400). */
export function usePoLines(params: Omit<PoLineQuery, 'company_id'> & { company_id: number | null }, enabled = true) {
  const companyId = params.company_id ?? 0
  return useQuery({
    queryKey: queryKeys.inventory.poLines({ ...params, company_id: companyId }),
    queryFn: () => poLinesApi.list({ ...params, company_id: companyId }),
    enabled: enabled && companyId > 0,
    placeholderData: keepPreviousData,
  })
}

/** Tạo *Lần nhận mới* cho một dòng ĐMH; xong thì dọn danh sách dòng ĐMH và cụm nhận hàng (lần giao mới hiện ở đó). */
export function useCreatePoLineDelivery() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ poItemId, warehouseId }: { poItemId: number; warehouseId: number }) =>
      poLinesApi.createDelivery(poItemId, warehouseId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.poLinesAll() })
      void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.receivingAll() })
      //  Lần giao mới nằm trên ĐMH: màn chi tiết ĐMH phải thấy nó.
      void queryClient.invalidateQueries({ queryKey: queryKeys.procurement.all })
    },
  })
}
