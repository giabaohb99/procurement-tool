import { useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { useProductStock } from '../hooks/use-product-related'
import { splitCartons } from '../utils/carton-split'

function currentMonth(): string {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}

/** "53" -> "53 (2 thùng + 5)" khi có quy cách thùng. */
function QtyWithCartons({
  qty,
  cartonQty,
  unit,
}: {
  qty: number
  cartonQty: number
  unit: string
}) {
  const split = splitCartons(qty, cartonQty)
  return (
    <span className="tabular-nums">
      {formatQuantity(qty)} {unit}
      {split && (
        <span className="block text-xs text-muted-foreground">
          {formatQuantity(split.cartons)} thùng
          {split.loose ? ` + ${formatQuantity(split.loose)} ${unit}` : ''}
        </span>
      )}
    </span>
  )
}

/**
 * Khối **Tồn kho** trên trang sản phẩm (kế hoạch 261207, 08/12/2026) — nhóm *Tồn kho* của bảng "Thông tin có trên trang Sản
 * phẩm": tồn trong kho thực theo pháp nhân và kho, tồn đầu kỳ / phát sinh nhập / phát sinh xuất / tồn cuối kỳ của tháng chọn,
 * quy ra thùng khi định mức bao bì có quy cách thùng, so với tồn tối thiểu. Lọc theo phạm vi tồn kho của người xem.
 */
export function ProductStockBlock({ productId }: { productId: number }) {
  const [month, setMonth] = useState(currentMonth)
  const { data, isLoading, isError } = useProductStock(productId, month)

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div className="space-y-1.5">
          <Label htmlFor={`stock-month-${productId}`}>Kỳ</Label>
          <Input
            id={`stock-month-${productId}`}
            type="month"
            className="h-9 w-44"
            value={month}
            max={currentMonth()}
            onChange={(e) => e.target.value && setMonth(e.target.value)}
          />
        </div>
        {data && data.min_stock != null && (
          <Badge
            variant="outline"
            className={cn(
              data.total.qty < data.min_stock
                ? 'border-rose-300 text-rose-700 dark:text-rose-400'
                : 'border-emerald-300 text-emerald-700 dark:text-emerald-400',
            )}
          >
            {data.total.qty < data.min_stock ? 'Dưới' : 'Đạt'} tồn tối thiểu{' '}
            {formatQuantity(data.min_stock)} {data.unit}
          </Badge>
        )}
      </div>

      {isLoading && <Skeleton className="h-32 w-full" />}
      {isError && <p className="text-sm text-muted-foreground">Không tải được tồn kho.</p>}
      {data && (
        <>
          <dl className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {(
              [
                ['Tồn đầu kỳ', data.period.opening],
                ['Phát sinh nhập', data.period.qty_in],
                ['Phát sinh xuất', data.period.qty_out],
                ['Tồn cuối kỳ', data.period.closing],
              ] as const
            ).map(([label, value]) => (
              <div key={label} className="rounded-md border px-3 py-2">
                <dt className="text-xs text-muted-foreground">{label}</dt>
                <dd className="text-base font-semibold">
                  <QtyWithCartons qty={value} cartonQty={data.carton_qty} unit={data.unit} />
                </dd>
              </div>
            ))}
          </dl>
          <p className="text-xs text-muted-foreground">
            Tính trên tồn thực tế (không gồm nhập tạm, hàng lỗi). Quy ra thùng theo quy cách thùng ở
            định mức bao bì
            {data.carton_qty > 0
              ? ` (${formatQuantity(data.carton_qty)} / thùng)`
              : ' (chưa khai nên chưa quy được)'}
            .
          </p>

          <section className="space-y-2">
            <div className="flex flex-wrap items-baseline justify-between gap-2 border-b pb-1">
              <h3 className="text-xs font-semibold tracking-wider text-muted-foreground uppercase">
                Tồn trong kho thực
              </h3>
              <Link
                className="text-sm text-primary underline-offset-4 hover:underline"
                to={appRoutes.inventory.stock}
              >
                Mở màn Tồn kho
              </Link>
            </div>
            {data.rows.length === 0 ? (
              <p className="text-sm text-muted-foreground">Chưa có tồn ở kho nào.</p>
            ) : (
              <div className="overflow-x-auto">
                <div className="min-w-[560px] text-sm">
                  <div className="grid grid-cols-[minmax(0,1fr)_8rem_6rem_6rem] gap-3 border-b py-1.5 text-xs font-semibold text-muted-foreground">
                    <span>Kho · Pháp nhân</span>
                    <span className="text-right">Thực tế</span>
                    <span className="text-right">Tạm</span>
                    <span className="text-right">Lỗi</span>
                  </div>
                  {data.rows.map((r) => (
                    <div
                      key={`${r.company_id}-${r.warehouse_code}`}
                      className="grid grid-cols-[minmax(0,1fr)_8rem_6rem_6rem] items-start gap-3 border-b py-2 last:border-b-0"
                    >
                      <span className="min-w-0">
                        <span
                          className="block truncate"
                          title={r.warehouse_name || r.warehouse_code}
                        >
                          {r.warehouse_code || r.warehouse_name || 'Chưa gắn kho'}
                        </span>
                        <span className="block truncate text-xs text-muted-foreground">
                          {r.company_name}
                        </span>
                      </span>
                      <span className="text-right">
                        <QtyWithCartons qty={r.qty} cartonQty={data.carton_qty} unit={r.unit} />
                      </span>
                      <span className="text-right tabular-nums">{formatQuantity(r.qty_temp)}</span>
                      <span className="text-right tabular-nums">
                        {formatQuantity(r.qty_defect)}
                      </span>
                    </div>
                  ))}
                  <div className="grid grid-cols-[minmax(0,1fr)_8rem_6rem_6rem] gap-3 border-t py-2 font-semibold">
                    <span>Tổng</span>
                    <span className="text-right">
                      <QtyWithCartons
                        qty={data.total.qty}
                        cartonQty={data.carton_qty}
                        unit={data.unit}
                      />
                    </span>
                    <span className="text-right tabular-nums">
                      {formatQuantity(data.total.qty_temp)}
                    </span>
                    <span className="text-right tabular-nums">
                      {formatQuantity(data.total.qty_defect)}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  )
}
