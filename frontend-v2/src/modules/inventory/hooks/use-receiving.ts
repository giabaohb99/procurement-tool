import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { receivingApi, warehouseKeeperApi } from '../api/receiving-api'
import type { DeliveryPatchInput, ReceiptInput, WarehouseKeeperInput } from '../types/receiving'

/** Danh sách *Nhận hàng theo ĐMH*; lọc, xếp, phân trang tại máy chủ. */
export function useReceivingPos(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.inventory.receivingPos(params),
    queryFn: () => receivingApi.listPos(params),
    placeholderData: keepPreviousData,
  })
}

/**
 * Kho của tôi và giá trị ô lọc của màn thủ kho. Chỉ cần `goods_receipt.read` (thay cho ba danh mục kho, công ty, thương hiệu
 * vốn đòi quyền riêng). Danh mục ít đổi nên giữ 5 phút.
 */
export function useReceivingFilterOptions({ enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.receivingFilterOptions(),
    queryFn: () => receivingApi.filterOptions(),
    staleTime: 5 * 60_000,
    enabled,
  })
}

export function useReceivingPo(id: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.receivingPo(id ?? 0),
    queryFn: () => receivingApi.getPo(id ?? 0),
    enabled: !!id,
  })
}

/**
 * Mọi thao tác ghi của màn thủ kho. Ghi, hủy lần nhận đổi cả tồn sổ kho và số nhận trên ĐMH nên dọn cụm nhận hàng, phiếu
 * kho và tồn; mọi thao tác đều đổi lần giao của ĐMH nên dọn luôn cụm thu mua (màn chi tiết ĐMH đang mở khỏi hiện số cũ
 * rồi lưu đè — lượt rà bao-CR-810).
 */
export function useReceivingMutations() {
  const queryClient = useQueryClient()
  const refreshReceiving = () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.receivingAll() }),
      queryClient.invalidateQueries({ queryKey: queryKeys.procurement.all }),
    ])
  const refreshAll = () =>
    Promise.all([
      refreshReceiving(),
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDocsAll() }),
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockBalancesAll() }),
    ])

  const record = useMutation({
    mutationFn: ({ poId, payload }: { poId: number; payload: ReceiptInput }) => receivingApi.recordReceipt(poId, payload),
    //  Hỏng ở bước xác nhận thì phiếu nháp nằm lại, lần giao ngoài kế hoạch đã tạo: vẫn phải nạp lại để thấy nút Thử ghi lại.
    onSettled: () => void refreshAll(),
  })
  const cancel = useMutation({
    mutationFn: ({ docId, reason }: { docId: number; reason: string }) => receivingApi.cancelReceipt(docId, reason),
    onSuccess: () => void refreshAll(),
  })
  const updateDelivery = useMutation({
    mutationFn: ({ deliveryId, payload }: { deliveryId: number; payload: DeliveryPatchInput }) =>
      receivingApi.updateDelivery(deliveryId, payload),
    onSuccess: () => void refreshReceiving(),
  })
  const removeDelivery = useMutation({
    mutationFn: (deliveryId: number) => receivingApi.deleteDelivery(deliveryId),
    onSuccess: () => void refreshReceiving(),
  })
  const retrySync = useMutation({
    mutationFn: (poId: number) => receivingApi.retrySync(poId),
    onSettled: () => void refreshAll(),
  })
  const skipDelta = useMutation({
    mutationFn: ({ rowId, reason }: { rowId: number; reason: string }) => receivingApi.skipDelta(rowId, reason),
    onSuccess: () => void refreshAll(),
  })
  return { record, cancel, updateDelivery, removeDelivery, retrySync, skipDelta }
}

/** Thủ kho được gán cho một kho (nhóm *Thủ kho* ở màn chi tiết kho). Tắt khi thiếu `role.read`. */
export function useWarehouseKeepers(warehouseId: number, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.warehouseKeepers(warehouseId),
    queryFn: () => warehouseKeeperApi.list(warehouseId),
    enabled: enabled && warehouseId > 0,
  })
}

export function useWarehouseKeeperMutations(warehouseId: number) {
  const queryClient = useQueryClient()
  //  Đường gán / gỡ trả lại cả danh sách mới: ghi thẳng vào bộ nhớ, khỏi gọi lại.
  const store = (rows: Awaited<ReturnType<typeof warehouseKeeperApi.list>>) => {
    queryClient.setQueryData(queryKeys.inventory.warehouseKeepers(warehouseId), rows)
    void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.receivingAll() })
  }
  const add = useMutation({
    mutationFn: (payload: WarehouseKeeperInput) => warehouseKeeperApi.add(warehouseId, payload),
    onSuccess: store,
  })
  const remove = useMutation({
    mutationFn: (keeperId: number) => warehouseKeeperApi.remove(warehouseId, keeperId),
    onSuccess: store,
  })
  return { add, remove }
}
