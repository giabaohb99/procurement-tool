import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { stockApi } from '../api/stock-api'
import type { ConfirmLineQty, ScrapDraftPayload, TransitReceivePayload } from '../types/stock-doc'

/** Danh sách phiếu kho; lọc, xếp, phân trang tại máy chủ. */
export function useStockDocs(params: ListParams, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDocs(params),
    queryFn: () => stockApi.listDocs(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

/**
 * Cột *Kiểm duyệt* của màn 5 (phase-02 mục 12.5): phiên duyệt của cả trang trong một lượt gọi, không gọi từng dòng. Trang rỗng
 * thì không gọi.
 */
export function useStockDocReviewStrips(ids: number[]) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDocReviewStrips(ids),
    queryFn: () => stockApi.reviewStrips(ids),
    enabled: ids.length > 0,
    placeholderData: keepPreviousData,
  })
}

export function useStockDoc(id: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDoc(id ?? 0),
    queryFn: () => stockApi.getDoc(id ?? 0),
    enabled: !!id,
  })
}

/**
 * Tồn trước / tồn sau của phiếu đã vào sổ (soát dev 21/12): chỉ hỏi khi phiếu không còn là nháp (`enabled`). Khóa nằm dưới gốc
 * `stockDocsAll` nên xác nhận, hủy phiếu dọn luôn.
 */
export function useStockDocPostedStock(id: number | null, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDocPostedStock(id ?? 0),
    queryFn: () => stockApi.postedStock(id ?? 0),
    enabled: enabled && !!id,
  })
}

/**
 * Mọi thao tác ghi của phiếu kho. Xác nhận, hủy phiếu đổi luôn tồn nên dọn cả cụm tồn kho; lưu nháp chỉ dọn phiếu.
 * Không tự bật toast lỗi ở đây: lưu / xóa đã có toast chung của `httpClient`, xác nhận / hủy thì màn tự bày lỗi chặn.
 */
export function useStockDocMutations() {
  const queryClient = useQueryClient()
  const refreshDocs = () => queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDocsAll() })
  //  F6 (bấm thử 15/12): hủy phiếu rút phiên duyệt ở máy chủ mà thẻ *Lịch sử phê duyệt* vẫn *Đang chạy* tới khi tải lại.
  //  Xác nhận, nhận hàng, hủy, gửi kiểm duyệt lại đều mở / đóng phiên: dọn cả cụm duyệt (dấu vết, việc của tôi, phiên theo phiếu).
  const refreshApproval = () => queryClient.invalidateQueries({ queryKey: queryKeys.approval.all })
  const refreshStock = () =>
    Promise.all([
      refreshDocs(),
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockBalancesAll() }),
      queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockSerialsAll() }),
      refreshApproval(),
    ])

  const save = useMutation({
    mutationFn: ({ id, payload }: { id: number | null; payload: Record<string, unknown> }) =>
      id ? stockApi.updateDoc(id, payload) : stockApi.createDoc(payload),
    onSuccess: () => void refreshDocs(),
  })
  const remove = useMutation({
    mutationFn: (id: number) => stockApi.deleteDoc(id),
    onSuccess: () => void refreshDocs(),
  })
  const copy = useMutation({
    mutationFn: (id: number) => stockApi.copyDoc(id),
    onSuccess: () => void refreshDocs(),
  })
  const fillCount = useMutation({
    mutationFn: (id: number) => stockApi.fillCountLines(id),
    onSuccess: () => void refreshDocs(),
  })
  const preview = useMutation({ mutationFn: (id: number) => stockApi.previewDoc(id) })
  const confirm = useMutation({
    mutationFn: ({ id, acknowledged, lines }: { id: number; acknowledged: boolean; lines?: ConfirmLineQty[] }) =>
      stockApi.confirmDoc(id, acknowledged, lines),
    onSuccess: (result) => {
      if (result.posted) void refreshStock()
    },
  })
  const cancel = useMutation({
    mutationFn: ({ id, reason, useOriginalDate }: { id: number; reason: string; useOriginalDate: boolean }) =>
      stockApi.cancelDoc(id, reason, useOriginalDate),
    onSuccess: () => void refreshStock(),
  })
  const receive = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: TransitReceivePayload }) => stockApi.receiveDoc(id, payload),
    onSuccess: () => void refreshStock(),
  })
  const startReview = useMutation({
    mutationFn: (id: number) => stockApi.startReview(id),
    //  Cả danh sách (cột *Kiểm duyệt*) chứ không riêng phiếu này.
    onSuccess: () => void Promise.all([refreshDocs(), refreshApproval()]),
  })
  return { save, remove, copy, fillCount, preview, confirm, cancel, receive, startReview }
}

/**
 * Chuyển hủy nhanh (phase-02 mục 11.3): lập phiếu chuyển dạng hủy nháp. Phiếu nháp chưa đổi tồn nên chỉ dọn danh sách
 * phiếu; không bật toast lỗi ở đây vì hộp tự bày lỗi tại dòng.
 */
export function useCreateScrapDraft() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: ScrapDraftPayload) => stockApi.createScrapDraft(payload),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockDocsAll() }),
  })
}
