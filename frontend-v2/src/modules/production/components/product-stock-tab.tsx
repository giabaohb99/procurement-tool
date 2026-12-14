import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useStockBalances } from '@/modules/inventory/hooks/use-stock-balances'
import { formatBrandName } from '@/modules/inventory/utils/stock-brand'
import { buildScopeNotice } from '@/modules/inventory/utils/stock-scope'
import { Badge } from '@/shared/ui/badge'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'

/** Số dòng tồn tối đa hiện ở tab; một mã nằm ở nhiều kho x thương hiệu x tình trạng x lô vẫn hiếm khi tới ngần này. */
const PAGE_SIZE = 100

/**
 * Tab **Tồn kho** của trang chi tiết sản phẩm (anh Được 12/12/2026: "hiện luôn tồn kho hiện có theo API").
 *
 * Chỉ ĐỌC `GET /api/stock/balances?product_id=` của phần Kho sản xuất — tồn không lưu trên sản phẩm (thiết kế Kho: tồn chỉ ở sổ
 * kho). Máy chủ lọc theo quyền `stock.read` và phạm vi công ty của dòng tồn; cột giá trị chỉ có khi người xem có
 * `stock_value.read` trong phạm vi đó. Tab chỉ hiện với người có `stock.read` (khai ở `product-crud.tsx`); nhánh thiếu quyền bên dưới
 * là lưới an toàn khi component được dùng chỗ khác.
 */
export function ProductStockTab({ productId }: { productId: number }) {
  const { can } = usePermission()
  const canRead = can('stock', 'read')
  const canSeeValue = can('stock_value', 'read')
  const { data, isLoading, isError } = useStockBalances(
    { product_id: productId, has_stock: 1, page_size: PAGE_SIZE },
    { enabled: canRead && productId > 0 },
  )

  if (!canRead) {
    return (
      <p className="py-8 text-center text-sm text-muted-foreground">
        Bạn chưa được cấp quyền xem tồn kho.
      </p>
    )
  }
  if (isLoading)
    return <p className="py-8 text-center text-sm text-muted-foreground">Đang tải tồn kho…</p>
  if (isError)
    return (
      <p className="py-8 text-center text-sm text-destructive">
        Không tải được tồn kho. Thử lại sau.
      </p>
    )

  const rows = data?.items ?? []
  if (rows.length === 0) {
    return (
      <p className="py-8 text-center text-sm text-muted-foreground">
        {buildScopeNotice(data?.scope_message) ?? 'Mã này hiện không còn tồn ở kho nào.'}
      </p>
    )
  }
  const unit = rows[0]?.unit_name ?? ''
  const total = rows.reduce((sum, r) => sum + Number(r.qty ?? 0), 0)
  const showValue = canSeeValue && rows.some((r) => r.can_see_value)

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
        <span>
          Tổng tồn:{' '}
          <span className="font-semibold tabular-nums">
            {formatQuantity(total)} {unit}
          </span>
          {(data?.total ?? rows.length) > rows.length && (
            <span className="ml-2 text-muted-foreground">
              (hiện {rows.length} / {data?.total} dòng đầu)
            </span>
          )}
        </span>
        <Link to={appRoutes.inventory.stock} className="text-primary hover:underline">
          Mở màn Tồn kho
        </Link>
      </div>
      <div className="overflow-x-auto rounded-md border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Kho</TableHead>
              <TableHead>Thương hiệu</TableHead>
              <TableHead>Tình trạng</TableHead>
              <TableHead>Lô</TableHead>
              <TableHead className="text-right">Số lượng</TableHead>
              {showValue && <TableHead className="text-right">Giá trị</TableHead>}
            </TableRow>
          </TableHeader>
          <TableBody>
            {rows.map((r) => (
              <TableRow key={r.id}>
                <TableCell className="font-medium">{r.warehouse_name || '—'}</TableCell>
                <TableCell>{formatBrandName(r.brand_name)}</TableCell>
                <TableCell>
                  <Badge variant={r.condition === 1 ? 'secondary' : 'outline'}>
                    {r.condition_label || r.condition}
                  </Badge>
                </TableCell>
                <TableCell className="text-muted-foreground">{r.lot_no || '—'}</TableCell>
                <TableCell className="text-right tabular-nums">
                  {formatQuantity(r.qty)} {r.unit_name}
                </TableCell>
                {showValue && (
                  <TableCell className="text-right tabular-nums">
                    {r.can_see_value && r.value !== undefined ? formatMoney(r.value) : '—'}
                  </TableCell>
                )}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  )
}
