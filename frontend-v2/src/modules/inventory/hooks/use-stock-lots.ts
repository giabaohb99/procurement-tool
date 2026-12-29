import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { stockLotApi } from '../api/stock-lot-api'
import type { StockLotPatch } from '../types/stock-lot'
import { toNumber } from '../utils/stock-doc-form'

/** Một lô cho hộp chi tiết lô (KB05). */
export function useStockLot(id: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.stockLot(id ?? 0),
    queryFn: () => stockLotApi.getLot(id ?? 0),
    enabled: !!id,
  })
}

/** Sửa lô xong: nạp lại lô, báo cáo (KB05 ghi số lô, hạn), tồn theo kho con và phiếu (ô Lô của dòng). */
export function useUpdateStockLot() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: ({ id, patch }: { id: number; patch: StockLotPatch }) => stockLotApi.updateLot(id, patch),
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: queryKeys.inventory.stockLotsAll() })
      void client.invalidateQueries({ queryKey: queryKeys.inventory.stockReports() })
      void client.invalidateQueries({ queryKey: queryKeys.inventory.stockBalancesAll() })
      void client.invalidateQueries({ queryKey: queryKeys.inventory.stockSerialsAll() })
      void client.invalidateQueries({ queryKey: ['inventory', 'site-matrix'] })
      void client.invalidateQueries({ queryKey: ['inventory', 'stock-docs'] })
    },
  })
}

/** Lô đã có khớp số lô vừa gõ ở dòng nhập; `lotNo` rỗng là chưa hỏi. */
export function useLotMatch(productId: number, lotNo: string, supplierId: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.stockLotMatch(productId, lotNo, supplierId),
    queryFn: () => stockLotApi.matchLots(productId, lotNo, supplierId),
    enabled: Boolean(productId && lotNo),
    staleTime: 30 * 1000,
    retry: false,
  })
}

/** Một mục của hộp chọn lô: lô (hoặc dòng tồn không lô khi `lot_id` trống) kèm hạn dùng và số còn nếu được xem tồn. */
export interface LotOption {
  lot_id: number | null
  lot_no: string
  exp_date: string | null
  /** Số còn ở kho của phiếu; `null` khi hộp không hỏi tồn (phiếu nhập, người thiếu `stock.read`). */
  qty: number | null
  /** Nơi làm ra của lô; chỉ có khi hộp gợi ý lô đã có (không hỏi tồn), để dòng nhập lọc theo nhà cung cấp của phiếu. */
  supplier_id?: number | null
}

/**
 * Mục của hộp chọn lô. `withStock` (phiếu xuất, chuyển, dòng giảm; người có `stock.read`): dòng tồn còn hàng ở kho của phiếu,
 * xếp theo thứ tự máy chọn lô (thiết kế 08 mục 3.3); dòng tồn cùng lô ở nhiều ngăn, nhiều thương hiệu gộp một mục. Còn lại:
 * lô đã có của mã, không có số tồn. Chỉ hỏi khi hộp mở (`enabled`).
 */
export function useLotOptions(
  productId: number | null,
  warehouseId: number | null,
  withStock: boolean,
  enabled: boolean,
) {
  const stock = withStock && !!warehouseId
  return useQuery({
    queryKey: queryKeys.inventory.stockLotOptions(productId ?? 0, stock ? warehouseId : null, stock),
    queryFn: async (): Promise<LotOption[]> => {
      if (stock) {
        const page = await stockLotApi.listLotStock(warehouseId ?? 0, productId ?? 0)
        return mergeLotStock(
          page.items.map((row) => ({
            lot_id: row.lot_id,
            lot_no: row.lot_no ?? '',
            exp_date: row.exp_date ?? null,
            qty: toNumber(row.qty) ?? 0,
          })),
        )
      }
      const lots = await stockLotApi.listLots(productId ?? 0)
      return lots.map((lot) => ({ lot_id: lot.id, lot_no: lot.lot_no, exp_date: lot.exp_date, qty: null, supplier_id: lot.supplier_id }))
    },
    enabled: enabled && !!productId,
    staleTime: 30 * 1000,
  })
}

/** Gộp các dòng tồn cùng lô (giữ thứ tự lần gặp đầu, đúng thứ tự máy chủ xếp), cộng số còn. */
export function mergeLotStock(rows: readonly LotOption[]): LotOption[] {
  const out: LotOption[] = []
  const byLot = new Map<string, LotOption>()
  for (const row of rows) {
    const key = row.lot_id === null ? 'none' : String(row.lot_id)
    const seen = byLot.get(key)
    if (seen) {
      seen.qty = (seen.qty ?? 0) + (row.qty ?? 0)
      continue
    }
    const item = { ...row }
    byLot.set(key, item)
    out.push(item)
  }
  return out
}
