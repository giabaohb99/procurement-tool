import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { isMock } from '../api/data-source'
import { isReceiptOffline, productionReceiptApi, type LineQtyInput } from '../api/production-receipt-api'
import { APPROVAL_STATE } from '../config/order-status'
import { MockApiError } from '../mock/mock-util'
import type { ProductionOrderDetail } from '../types/production-order'
import { showWarnings } from './use-production-orders'
import type { ReceiptSaveInput, ReceiptSaveResult, StatusChanged } from '../types/production-receipt'

/**
 * Các lần nhập của một dòng đơn, cho bảng trong popup dòng. Máy chủ trả cả dòng lẫn lần nhập ở một đường (mục 7.1), nên
 * dùng chung khóa với `useOrderLine` của nửa trên popup: mở popup chỉ gọi một lần.
 */
export function useLineReceipts(orderId: number, lineId: number) {
  return useQuery({
    queryKey: isMock('receipt')
      ? queryKeys.productionOrder.card(orderId, `line-receipts-${lineId}`)
      : queryKeys.productionOrder.line(orderId, lineId),
    queryFn: () => productionReceiptApi.ofLine(orderId, lineId),
    enabled: !isReceiptOffline(),
  })
}

/**
 * Câu nhắc khi ghi lần nhập cho đơn chưa đủ điều kiện (plan điều 46), chỉ nhắc, không chặn. Đọc gói đơn trang chi tiết đã
 * tải sẵn trong bộ nhớ đệm, không gọi thêm: mở popup vẫn chỉ gọi một đường.
 */
export function useReceiptOrderNotice(orderId: number): string {
  const { data: order } = useQuery<ProductionOrderDetail>({
    queryKey: queryKeys.productionOrder.detail(orderId),
    enabled: false,
  })
  if (!order) return ''
  if (order.approval_state !== APPROVAL_STATE.APPROVED) return 'Đơn chưa đủ duyệt'
  return order.sent_date ? '' : 'Đơn chưa có ngày gửi đơn'
}

/** Mọi lần nhập của đơn, cho thẻ *Nhập kho* của trang chi tiết. */
export function useOrderReceipts(orderId: number) {
  return useQuery({
    queryKey: queryKeys.productionOrder.card(orderId, 'receipts'),
    queryFn: () => productionReceiptApi.ofOrder(orderId),
    enabled: !isReceiptOffline(),
  })
}

/** Hai câu này đã nằm sẵn trên bảng từ lúc mở (`useReceiptOrderNotice`), không báo lại sau khi lưu. */
const SHOWN_ON_GRID = new Set(['order_not_approved', 'order_not_sent'])

function announceStatus(changed: StatusChanged | null | undefined) {
  if (changed) toast.info(`Trạng thái đơn: ${changed.to_label}`)
}

/** Ví dụ: *Đã lưu: tạo 1 phiếu kho, sửa 2 lần nhập.* Số sửa gồm cả lần chỉ đổi Lab, ghi chú nên không gọi là phiếu kho. */
function announceSaved({ summary, status_changed, warnings }: ReceiptSaveResult) {
  const parts = [
    summary.created > 0 && `tạo ${summary.created} phiếu kho`,
    summary.updated > 0 && `sửa ${summary.updated} lần nhập`,
    summary.cancelled > 0 && `hủy ${summary.cancelled} phiếu kho`,
  ].filter(Boolean)
  toast.success(parts.length > 0 ? `Đã lưu: ${parts.join(', ')}.` : 'Đã lưu.')
  if (summary.failed > 0) {
    toast.warning(`${summary.failed} lần nhập đã lưu nhưng chưa vào được sổ kho. Xem cột Sổ kho rồi bấm Làm lại.`)
  }
  announceStatus(status_changed)
  showWarnings(warnings?.filter((warning) => !SHOWN_ON_GRID.has(warning.code)))
}

/**
 * Thao tác ghi của bảng nhập kho. Số trên đơn, tiến độ của yêu cầu, màn Tiến độ và nhật ký đều đổi theo nên làm mới
 * cả bốn nhánh.
 */
export function useReceiptMutations(orderId: number, lineId: number) {
  const queryClient = useQueryClient()
  const refresh = () =>
    Promise.all(
      [
        queryKeys.productionOrder.all,
        queryKeys.productionRequest.all,
        queryKeys.productionProgress.all,
        ['audit-logs', 'production_order', orderId],
      ].map((queryKey) => queryClient.invalidateQueries({ queryKey })),
    )
  //  Lỗi máy chủ của thao tác ghi đã có thông báo tự động ở `httpClient`; chỉ lỗi của dữ liệu mẫu phải tự báo.
  const onError = (error: unknown) => {
    if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
  }
  return {
    refresh,
    save: useMutation({
      mutationFn: (input: ReceiptSaveInput) => productionReceiptApi.save(orderId, lineId, input),
      onSuccess: (result) => {
        announceSaved(result)
        return refresh()
      },
      onError,
    }),
    saveQty: useMutation({
      mutationFn: (input: LineQtyInput) => productionReceiptApi.saveQty(orderId, lineId, input),
      onSuccess: (result) => {
        toast.success('Đã lưu dòng')
        announceStatus(result?.status_changed)
        return refresh()
      },
      onError,
    }),
    retry: useMutation({
      mutationFn: (receiptId: number) => productionReceiptApi.retry(orderId, receiptId),
      onSuccess: (result) => {
        if (result.state === 4) toast.warning(`Vẫn chưa vào được sổ kho: ${result.sync_error}`)
        else toast.success('Đã ghi vào sổ kho')
        showWarnings(result.warnings)
        return refresh()
      },
      onError,
    }),
  }
}
