import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { heirsOfMovedTests, spreadLab } from '../additions/lot-test'
import { readAdditions, updateAdditions } from '../additions/store'
import { isMock } from '../api/data-source'
import { getProductionOrder } from '../api/production-order-api'
import { isReceiptOffline, productionReceiptApi, type LineQtyInput } from '../api/production-receipt-api'
import { APPROVAL_STATE } from '../config/order-status'
import { MockApiError } from '../mock/mock-util'
import { useSaveMutation } from './use-save-mutation'
import type { ProductionOrderDetail } from '../types/production-order'
import { showWarnings } from './use-production-orders'
import type { ApiWarning } from '../types/common'
import { todayIso } from '../utils/parse-typed-date'
import type { OrderLineReceipts, ReceiptSaveInput, ReceiptSaveResult, StatusChanged } from '../types/production-receipt'

const lineReceiptsKey = (orderId: number, lineId: number) =>
  isMock('receipt')
    ? queryKeys.productionOrder.card(orderId, `line-receipts-${lineId}`)
    : queryKeys.productionOrder.line(orderId, lineId)

/**
 * Các lần nhập của một dòng đơn, cho bảng trong popup dòng. Máy chủ trả cả dòng lẫn lần nhập ở một đường (mục 7.1), nên
 * dùng chung khóa với `useOrderLine` của nửa trên popup: mở popup chỉ gọi một lần.
 */
export function useLineReceipts(orderId: number, lineId: number) {
  return useQuery({
    queryKey: lineReceiptsKey(orderId, lineId),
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
    queryFn: () => getProductionOrder(orderId),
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
function announceSaved({ receipts, summary, status_changed, warnings }: ReceiptSaveResult) {
  const waiting = receipts.filter((receipt) => receipt.state === 1).length
  const parts = [
    summary.created > 0 && `tạo ${summary.created} phiếu kho`,
    summary.updated > 0 && `sửa ${summary.updated} lần nhập`,
    summary.cancelled > 0 && `hủy ${summary.cancelled} phiếu kho`,
  ].filter(Boolean)
  if (waiting > 0) toast.success(`Đã lưu ${waiting} lần nhập, đang ghi sổ kho lần lượt.`)
  else toast.success(parts.length > 0 ? `Đã lưu: ${parts.join(', ')}.` : 'Đã lưu.')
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
    save: useSaveMutation({
      //  Test theo lô: ô Lab nhập ở một phiếu áp cho cả lô, dù nhập ở popup hay ở bảng kiểu Excel.
      mutationFn: async (input: ReceiptSaveInput) => {
        const receipts = queryClient.getQueryData<OrderLineReceipts>(lineReceiptsKey(orderId, lineId))?.receipts ?? []
        const result = await productionReceiptApi.save(orderId, lineId, spreadLab(input, receipts, todayIso()))
        const moved = heirsOfMovedTests(input, receipts).filter(([from]) => readAdditions().tests[from])
        if (moved.length) updateAdditions((draft) => {
          for (const [from, to] of moved) {
            draft.tests[to] = { ...draft.tests[from], receiptId: to }
            delete draft.tests[from]
          }
        })
        return result
      },
      onSuccess: (result) => {
        announceSaved(result)
        return refresh()
      },
      onError,
    }),
    saveQty: useSaveMutation({
      mutationFn: (input: LineQtyInput) => productionReceiptApi.saveQty(orderId, lineId, input),
      onSuccess: (result) => {
        toast.success('Đã lưu dòng')
        announceStatus(result?.status_changed)
        return refresh()
      },
      onError,
    }),
    retry: useSaveMutation({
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

export interface PostingProgress {
  done: number
  total: number
  /** Lần nhập đang ghi. */
  currentId: number
}

/**
 * Ghi sổ kho lần lượt cho các lần nhập đang chờ (plan điều 53): mỗi lần một lượt gọi, dòng nào xong thì đổi ngay trên bảng.
 * Lần nào ghi lỗi thì lỗi nằm ở dòng đó và đi tiếp; máy chủ không trả lời thì dừng, phần còn lại vẫn chờ ghi sổ. Đóng popup
 * thì dừng sau lần đang ghi.
 */
export function usePostingQueue(orderId: number, lineId: number, refresh: () => Promise<unknown>) {
  const queryClient = useQueryClient()
  const [progress, setProgress] = useState<PostingProgress | null>(null)
  const mountedRef = useRef(true)
  useEffect(() => {
    mountedRef.current = true
    return () => {
      mountedRef.current = false
    }
  }, [])

  /** Trả `true` khi mọi lần đều đã khớp sổ. */
  const run = async (ids: number[]): Promise<boolean> => {
    let failed = 0
    let done = 0
    const warnings: ApiWarning[] = []
    try {
      for (const currentId of ids) {
        if (!mountedRef.current) break
        setProgress({ done, total: ids.length, currentId })
        const { warnings: more = [], ...result } = await productionReceiptApi.retry(orderId, currentId)
        if (result.state === 4) failed += 1
        warnings.push(...more)
        done += 1
        queryClient.setQueryData<OrderLineReceipts>(
          lineReceiptsKey(orderId, lineId),
          (line) =>
            line && {
              ...line,
              receipts: line.receipts.map((receipt) => (receipt.id === result.id ? { ...receipt, ...result } : receipt)),
            },
        )
      }
    } catch (error) {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    }
    //  Số trên đơn chỉ tính lần đã khớp sổ, nên làm mới cả đơn sau khi dừng, kể cả dừng giữa chừng.
    await refresh()
    setProgress(null)
    //  Nhiều lần nhập thường dính cùng một câu nhắc: mỗi câu báo một lần.
    showWarnings([...new Map(warnings.map((warning) => [warning.message, warning])).values()])
    if (failed > 0) toast.warning(`${failed} lần nhập chưa vào được sổ kho. Xem cột Sổ kho rồi bấm Làm lại.`)
    else if (done === ids.length) toast.success(`Đã ghi sổ kho ${done} lần nhập`)
    return failed === 0 && done === ids.length
  }

  return { progress, run }
}
