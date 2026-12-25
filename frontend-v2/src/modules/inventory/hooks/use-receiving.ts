import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { receivingApi } from '../api/receiving-api'
import type { DeliveryPatchInput, ReceiptCorrectInput, ReceiptInput } from '../types/receiving'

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

/**
 * Lô đã có của mã theo NCC của đơn, cho gợi ý ô *Số lô* (G1). Chỉ hỏi khi hộp đã mở bảng lô. `q` = hỏi thêm theo số lô đang gõ
 * (G1a), giữ kết quả lần trước trong lúc chờ để gợi ý không nháy.
 */
export function useReceivingLots(productId: number | null | undefined, supplierCode: string, enabled: boolean, q = '') {
  return useQuery({
    queryKey: queryKeys.inventory.receivingLots(productId ?? 0, supplierCode, q),
    queryFn: () => receivingApi.listLots(productId ?? 0, supplierCode, q),
    enabled: enabled && Boolean(productId),
    staleTime: 60_000,
    placeholderData: q ? keepPreviousData : undefined,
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
 * Nhật ký một lần giao: ai ghi nhận, hủy lần nhận, sửa kết quả kiểm, lúc nào. Chỉ gọi khi người dùng mở mục *Nhật ký*
 * (`enabled`); khóa nằm dưới `receivingAll` nên ghi, hủy, sửa xong tự nạp lại.
 */
export function useReceivingDeliveryLog(deliveryId: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.inventory.receivingDeliveryLog(deliveryId),
    queryFn: () => receivingApi.deliveryLog(deliveryId),
    enabled: enabled && deliveryId > 0,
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
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockSerialsAll() }),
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
  //  Sửa số nhận: hủy lần cũ rồi ghi lần mới ở máy chủ. Hủy xong mà ghi hỏng thì lần cũ đã mất: lỗi cũng phải nạp lại.
  const correct = useMutation({
    mutationFn: ({ docId, ...payload }: { docId: number } & ReceiptCorrectInput) => receivingApi.correctReceipt(docId, payload),
    onSettled: () => void refreshAll(),
  })
  //  Ghi vào sổ kho phần lệch: máy chủ sinh phiếu Từ ĐMH; đổi sổ kho và phần chờ nên nạp lại cả cụm.
  const fillStock = useMutation({
    mutationFn: ({ deliveryId, qty }: { deliveryId: number; qty: number }) => receivingApi.fillStock(deliveryId, qty),
    onSettled: () => void refreshAll(),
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
  //  Chọn quy cách: máy chủ ghi sổ kho và xóa dòng chờ; lỗi (bấm lần hai, đơn khóa) cũng nạp lại để thấy số mới.
  const packDelta = useMutation({
    mutationFn: ({ rowId, entryFactor }: { rowId: number; entryFactor: number }) => receivingApi.packDelta(rowId, entryFactor),
    onSettled: () => void refreshAll(),
  })
  return { record, cancel, correct, fillStock, updateDelivery, removeDelivery, retrySync, skipDelta, packDelta }
}
