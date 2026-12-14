import { keepPreviousData, useQueries, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { salesOrderApi } from '../api/sales-order-api'
import type { SalesOrderLine, StockCheckRow } from '../types/sales-order'
import { alignStockChecks } from '../utils/stock-choice'

export function useSalesOrders(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.crm.orders(params),
    queryFn: () => salesOrderApi.list(params),
    placeholderData: keepPreviousData,
  })
}

export function useSalesOrder(id: number) {
  return useQuery({
    queryKey: queryKeys.crm.order(id),
    queryFn: () => salesOrderApi.get(id),
    enabled: id > 0,
  })
}

/** Người lập (chụp từ tài khoản), công ty bán, người duyệt chọn được kèm hạn mức. */
export function useSalesOrderPickOptions(enabled = true) {
  return useQuery({
    queryKey: queryKeys.crm.orderPickOptions(),
    queryFn: () => salesOrderApi.pickOptions(),
    enabled,
    staleTime: 5 * 60_000,
  })
}

/** Tồn thành phẩm của các mã trên đơn — chỉ gọi khi hộp Tra cứu số lượng tồn đang mở. */
export function useSalesOrderStock(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.crm.orderStock(id),
    queryFn: () => salesOrderApi.stockLookup(id),
    enabled: enabled && id > 0,
  })
}

export function useApprovalLimits(enabled = true) {
  return useQuery({
    queryKey: queryKeys.crm.approvalLimits(),
    queryFn: () => salesOrderApi.listApprovalLimits(),
    enabled,
  })
}

/**
 * Số ngày quy định để có hàng DÀI NHẤT trong các mã của đơn — dùng tính cờ Đơn gấp ngay trên trang đơn. `undefined` khi chưa
 * có mã nào hoặc số chưa về.
 */
export function useSalesOrderLeadDays(productCodes: string[]): number | undefined {
  const codes = Array.from(new Set(productCodes.map((c) => c.trim()).filter(Boolean))).sort()
  const results = useQueries({
    queries: codes.map((code) => ({
      queryKey: queryKeys.crm.leadDays(code),
      queryFn: () => salesOrderApi.leadDays(code),
      staleTime: 10 * 60_000,
    })),
  })
  const days = results.map((r) => r.data?.standard_production_days)
  if (!codes.length || days.some((d) => d === undefined)) return undefined
  return Math.max(...(days as number[]))
}

/** Dòng công thức chọn được theo tên pháp lý của một dòng hàng (không lộ mã ruột). */
export function useSalesOrderFormulaLines(legalName: string, productCode: string, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.crm.formulaLines(legalName, productCode),
    queryFn: () => salesOrderApi.formulaLines(legalName, productCode),
    enabled: enabled && legalName.trim().length > 0,
    staleTime: 5 * 60_000,
  })
}

/**
 * Đối chiếu tồn kho thành phẩm theo từng dòng đang gõ. Trả mảng cùng chỉ số với `lines` (dòng chưa chọn mã là `undefined`).
 * Gõ số lượng thì đợi 400 ms mới hỏi; giữ kết quả cũ trong lúc chờ để cột không nháy.
 */
export function useStockCheck(
  lines: Pick<SalesOrderLine, 'product_code' | 'qty'>[],
  companyId: number,
  orderId: number,
  enabled: boolean,
): (StockCheckRow | undefined)[] {
  const asked = lines.filter((ln) => ln.product_code).map((ln) => ({ product_code: ln.product_code, qty: Number(ln.qty) || 0 }))
  const key = useDebouncedValue(JSON.stringify({ company_id: companyId, order_id: orderId, lines: asked }), 400)
  const body = JSON.parse(key) as { company_id: number; order_id: number; lines: { product_code: string; qty: number }[] }
  const { data } = useQuery({
    queryKey: queryKeys.crm.stockCheck(body),
    queryFn: () => salesOrderApi.stockCheck(body),
    enabled: enabled && body.lines.length > 0,
    placeholderData: keepPreviousData,
    staleTime: 15_000,
  })
  return alignStockChecks(lines, enabled ? data?.lines : undefined)
}
