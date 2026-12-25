import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { Card } from '@/shared/ui/card'
import { LOT_PICK_LIMIT, stockLotApi } from '../api/stock-lot-api'
import { qtyText } from '../utils/stock-matrix'
import { ExpiryCell } from './expiry-cell'

/** Lô còn hàng của mã, sắp hết hạn trước: người kiểm kho đối chiếu số lô, hạn dùng in trên bao. Mã không có lô nào thì không hiện khối này. */
export function ScanStockLots({ productId }: { productId: number }) {
  const { data, isError } = useQuery({
    queryKey: queryKeys.inventory.stockScanLots(productId),
    queryFn: () => stockLotApi.listProductLots(productId),
    staleTime: 0,
  })
  const lots = data?.items.filter((row) => row.lot_id) ?? []
  if (!isError && lots.length === 0) return null
  return (
    <section aria-labelledby="scan-lots">
      <h3 id="scan-lots" className="mb-2 text-sm font-semibold">Lô và hạn dùng</h3>
      <Card className="gap-0 p-0">
        {isError ? <p role="alert" className="p-4 text-sm">Không tải được số lô.</p> : (
          <ul className="divide-y">
            {lots.map((row) => (
              <li key={row.id} className="flex items-start gap-3 px-4 py-3 text-sm">
                <div className="min-w-0 flex-1">
                  <p className="font-medium wrap-anywhere">{row.lot_no}</p>
                  <p className="text-xs text-muted-foreground">Hạn dùng: {row.exp_date ? <ExpiryCell exp={row.exp_date} alwaysDays /> : 'chưa ghi'}</p>
                  <p className="text-xs text-muted-foreground">{[row.site_name, row.warehouse_name].filter(Boolean).join(' › ')}</p>
                </div>
                <span className="font-semibold tabular-nums">{qtyText(row.qty)}</span>
              </li>
            ))}
          </ul>
        )}
        {(data?.total ?? 0) > LOT_PICK_LIMIT && <p className="border-t px-4 py-2 text-xs text-muted-foreground">Mới hiện {LOT_PICK_LIMIT} dòng đầu, bấm Xem toàn bộ để xem hết.</p>}
      </Card>
    </section>
  )
}
