import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_CONDITION_CODE } from '@/shared/constants/statuses'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useStockBalances } from '@/modules/inventory/hooks/use-stock-balances'
import { formatBrandName } from '@/modules/inventory/utils/stock-brand'
import { buildScopeNotice } from '@/modules/inventory/utils/stock-scope'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'

/** Số dòng tồn tối đa hiện ở tab; một mã nằm ở nhiều kho x thương hiệu x tình trạng x lô vẫn hiếm khi tới ngần này. */
const PAGE_SIZE = 100

/** Màu nhãn tình trạng hàng theo MÃ (nhãn chữ do máy chủ trả): thường xanh lá, lỗi đỏ, thu hồi / chờ kiểm là hàng chờ xử lý. */
function conditionTone(condition: number): StatusTone {
  if (condition === STOCK_CONDITION_CODE.NORMAL) return 'done'
  if (condition === STOCK_CONDITION_CODE.DEFECT) return 'danger'
  return 'pending'
}

type StockRow = NonNullable<ReturnType<typeof useStockBalances>['data']>['items'][number]

function ConditionBadge({ row }: { row: StockRow }) {
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[conditionTone(row.condition)])}>
      {row.condition_label || row.condition}
    </Badge>
  )
}

/** Kho vật lý › kho con; kho cũ chưa xếp ba cấp chỉ có tên kho con. */
function WarehouseText({ row }: { row: StockRow }) {
  if (!row.site_name) return <span className="font-medium">{row.warehouse_name || '—'}</span>
  return (
    <span>
      <span className="font-medium">{row.site_name}</span>
      <span className="text-muted-foreground"> › {row.warehouse_name || '—'}</span>
    </span>
  )
}

/**
 * Hàng **dùng được** theo đúng luật ngăn của màn Tồn kho (máy chủ trả `bucket`, bản rà tích hợp N3 ngày 16/12/2026): không tính hàng
 * giữ hộ, chờ kiểm, lỗi, hủy, hàng đang trên đường (kho Đang vận chuyển) và hàng còn ở Kho cảng (màn Tồn kho xếp vào *đang tới*). Máy chủ cũ chưa trả `bucket` thì lùi về tình trạng
 * thường của hàng mình.
 */
function isUsable(row: StockRow): boolean {
  if (row.bucket) return row.bucket === 'usable' && (row.site_kind ?? '') !== 'transit' && row.site_kind !== 'port'
  return row.condition === STOCK_CONDITION_CODE.NORMAL && (row.owner_type ?? 1) === 1
}

/**
 * Ô giá trị. Máy chủ lưu `value` là số không âm mặc định 0 nên KHÔNG phân biệt được "chưa có giá" với "giá 0": dòng còn hàng mà giá
 * trị đúng 0 coi là chưa có giá và hiện dấu gạch kèm chú thích, chứ không hiện số 0 làm người xem tưởng hàng vô giá trị.
 */
function ValueText({ row }: { row: StockRow }) {
  if (!row.can_see_value || row.value === undefined) return <span>—</span>
  if (Number(row.qty) > 0 && Number(row.value) === 0) return <span className="text-muted-foreground" title="Chưa có giá">—</span>
  return <span className="tabular-nums">{formatMoney(row.value)}</span>
}

/**
 * Tab **Tồn kho** của trang chi tiết sản phẩm (anh Được 12/12/2026: "hiện luôn tồn kho hiện có theo API").
 *
 * Chỉ ĐỌC `GET /api/stock/balances?product_id=` của phần Kho sản xuất — tồn không lưu trên sản phẩm (thiết kế Kho: tồn chỉ ở sổ
 * kho). Máy chủ lọc theo quyền `stock.read` và phạm vi công ty của dòng tồn; cột giá trị chỉ có khi người xem có
 * `stock_value.read` trong phạm vi đó. Tab chỉ hiện với người có `stock.read` (khai ở `product-crud.tsx`); nhánh thiếu quyền bên dưới
 * là lưới an toàn khi component được dùng chỗ khác. Bảng dùng `DataTable` chung trong khung tab (duoc-CR-827).
 */
export function ProductStockTab({ productId }: { productId: number }) {
  const { can } = usePermission()
  const canRead = can('stock', 'read')
  const canSeeValue = can('stock_value', 'read')
  const { data, isLoading, isError, refetch } = useStockBalances(
    { product_id: productId, has_stock: 1, page_size: PAGE_SIZE },
    { enabled: canRead && productId > 0 },
  )
  const rows = data?.items
  const list = rows ?? []
  const showValue = canSeeValue && list.some((r) => r.can_see_value)
  const hasLot = list.some((r) => r.lot_no)

  const columns = useMemo<DataTableColumn<StockRow>[]>(() => {
    const cols: DataTableColumn<StockRow>[] = [
      { key: 'warehouse', header: 'Kho', width: 240, wrap: true, hideable: false, cell: (r) => <WarehouseText row={r} /> },
      { key: 'brand', header: 'Thương hiệu', width: 200, wrap: true, cell: (r) => formatBrandName(r.brand_name) },
      { key: 'condition', header: 'Tình trạng', width: 130, cell: (r) => <ConditionBadge row={r} /> },
    ]
    //  Không dòng nào có lô thì không dựng cột (cả cột toàn "—" chỉ tốn chỗ), như bảng dòng ruột ở tab Định mức.
    if (hasLot) cols.push({ key: 'lot_no', header: 'Lô', width: 140, cell: (r) => <span className="text-muted-foreground">{r.lot_no || '—'}</span> })
    cols.push({ key: 'qty', header: 'Số lượng', width: 150, align: 'right', cell: (r) => <span className="tabular-nums">{formatQuantity(r.qty)} {r.unit_name}</span> })
    if (showValue) cols.push({ key: 'value', header: 'Giá trị (VNĐ)', width: 160, align: 'right', cell: (r) => <ValueText row={r} /> })
    return cols
  }, [showValue, hasLot])

  if (!canRead) {
    return (
      <ProductTabSection>
        <ProductTabMessage>Bạn chưa được cấp quyền xem tồn kho.</ProductTabMessage>
      </ProductTabSection>
    )
  }

  const unit = list[0]?.unit_name ?? ''
  const sum = (rowsToSum: StockRow[]) => rowsToSum.reduce((acc, r) => acc + Number(r.qty ?? 0), 0)
  const usable = list.filter(isUsable)
  const hasOther = usable.length < list.length
  return (
    <ProductTabSection>
      <DataTable
        //  Tiêu đề + nút Mở màn Tồn kho nằm TRONG thanh công cụ của bảng (`toolbar` / `toolbarEnd`) để cùng một hàng với Tải lại và Cột.
        toolbar={
          list.length > 0 && (
            <p className="min-w-0 flex-[1_1_16rem] text-sm font-semibold [overflow-wrap:anywhere]">
              Tổng tồn: <span className="tabular-nums">{formatQuantity(sum(list))} {unit}</span>
              {hasOther && (
                <span className="ml-2 text-xs font-normal text-muted-foreground">
                  (gồm cả hàng chưa dùng được; dùng được {formatQuantity(sum(usable))} {unit})
                </span>
              )}
              {(data?.total ?? list.length) > list.length && (
                <span className="ml-2 text-xs font-normal text-muted-foreground">(hiện {list.length} / {data?.total} dòng đầu)</span>
              )}
            </p>
          )
        }
        toolbarEnd={
          <Button asChild size="sm" variant="outline">
            <Link to={appRoutes.inventory.stock}>Mở màn Tồn kho</Link>
          </Button>
        }
        columns={columns}
        rows={rows}
        getRowId={(r) => r.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được tồn kho. Thử lại sau."
        emptyMessage={buildScopeNotice(data?.scope_message) ?? 'Mã này hiện không còn tồn ở kho nào.'}
        storageKey="production.product-stock"
        onRefresh={() => void refetch()}
        mobileCard={(r) => (
          <div className="space-y-1 text-sm">
            <div className="flex items-center justify-between gap-2">
              <span className="font-medium"><WarehouseText row={r} /></span>
              <span className="tabular-nums">{formatQuantity(r.qty)} {r.unit_name}</span>
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
              <ConditionBadge row={r} />
              <span>{formatBrandName(r.brand_name)}</span>
              {r.lot_no && <span>Lô {r.lot_no}</span>}
              {showValue && <ValueText row={r} />}
            </div>
          </div>
        )}
      />
    </ProductTabSection>
  )
}
