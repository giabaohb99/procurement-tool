import { useQueryClient } from '@tanstack/react-query'
import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useStockBalances } from '@/modules/inventory/hooks/use-stock-balances'
import { formatBrandName } from '@/modules/inventory/utils/stock-brand'
import { describeExpiry, expiryClass, expiryText } from '@/modules/inventory/utils/lot-expiry'
import { buildScopeNotice } from '@/modules/inventory/utils/stock-scope'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { ProductIncomingText } from './product-incoming-text'
import { ProductTabHeader } from './product-tab-header'
import { PRODUCT_TAB_PRIMARY_BUTTON_CLASS } from './product-tab-header-style'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'
import { buildProductStockParams, isUsableStock, sumStockQty } from '../utils/product-stock'
import { ConditionBadge, StockBalanceCard, WarehouseText, type StockRow } from './stock-balance-card'

/** Ô hạn dùng của lô: ngày, kèm *(còn N ngày)* khi sắp hết hạn, đỏ khi đã hết hạn; cùng luật chữ và màu với màn Kho. */
export function ExpiryText({ exp }: { exp: string | null | undefined }) {
  const view = describeExpiry(exp)
  if (!view.date) return <span className="text-muted-foreground">—</span>
  return <span className={cn('tabular-nums', expiryClass(view.tone))}>{expiryText(view)}</span>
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
 *
 * duoc-CR-854 (nối với Kho của anh Bảo): nút **Xem chi tiết ở Kho** mở đúng trang một mã của Kho (`/inventory/items/<mã>`: số theo
 * kho con, nhập xuất, tiền trong kỳ) thay cho màn Tồn kho chung; dòng có lô hiện thêm cột **Hạn dùng** của lô.
 *
 * duoc-CR-879: cạnh tổng tồn có số **Đang về** (`ProductIncomingText`), hiện cả khi mã đã hết hàng.
 */
export function ProductStockTab({ productId, productCode, tracksStock = true }: { productId: number; productCode: string; tracksStock?: boolean }) {
  const { can } = usePermission()
  const canRead = can('stock', 'read')
  const canSeeValue = can('stock_value', 'read')
  const { data, isLoading, isError, isFetching, refetch } = useStockBalances(buildProductStockParams(productId), {
    enabled: canRead && productId > 0,
  })
  const queryClient = useQueryClient()
  //  Tải lại cả số *Đang về*: hai số đứng cạnh nhau mà một cũ một mới thì dễ đọc sai.
  const refresh = () => {
    void refetch()
    void queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockItem(productCode, {}) })
  }
  const rows = data?.items
  const list = rows ?? []
  const showValue = canSeeValue && list.some((r) => r.can_see_value)
  const hasLot = list.some((r) => r.lot_no)

  const columns = useMemo<DataTableColumn<StockRow>[]>(() => {
    const cols: DataTableColumn<StockRow>[] = [
      { key: 'warehouse', header: 'Kho', width: 220, wrap: true, hideable: false, cell: (r) => <WarehouseText row={r} /> },
      { key: 'brand', header: 'Thương hiệu', width: 150, wrap: true, cell: (r) => formatBrandName(r.brand_name) },
      { key: 'condition', header: 'Tình trạng', width: 110, cell: (r) => <ConditionBadge row={r} /> },
    ]
    //  Không dòng nào có lô thì không dựng cột (cả cột toàn "—" chỉ tốn chỗ), như bảng dòng ruột ở tab Định mức.
    if (hasLot) {
      cols.push({ key: 'lot_no', header: 'Lô', width: 120, wrap: true, cell: (r) => <span className="text-muted-foreground">{r.lot_no || '—'}</span> })
      cols.push({ key: 'exp_date', header: 'Hạn dùng', width: 200, wrap: true, cell: (r) => <ExpiryText exp={r.exp_date} /> })
    }
    cols.push({ key: 'qty', header: 'Số lượng', width: 125, align: 'right', cell: (r) => <span className="tabular-nums">{formatQuantity(r.qty)} {r.unit_name}</span> })
    if (showValue) cols.push({ key: 'value', header: 'Giá trị (VNĐ)', width: 135, align: 'right', cell: (r) => <ValueText row={r} /> })
    return cols
  }, [showValue, hasLot])

  if (!canRead) {
    return (
      <ProductTabSection>
        <ProductTabMessage>Bạn chưa được cấp quyền xem tồn kho.</ProductTabMessage>
      </ProductTabSection>
    )
  }

  //  duoc-CR-915: mã không quản tồn thì nói thẳng, đừng để bảng rỗng *Chưa có tồn* làm tưởng là hết hàng. Còn dòng tồn thì vẫn bày bảng.
  if (!tracksStock && rows && rows.length === 0) {
    return (
      <ProductTabSection>
        <ProductTabMessage>Mã này không quản tồn kho nên không nhập, xuất kho được.</ProductTabMessage>
      </ProductTabSection>
    )
  }

  const unit = list[0]?.unit_name ?? ''
  const sum = sumStockQty
  const usable = list.filter(isUsableStock)
  const hasOther = usable.length < list.length
  return (
    <ProductTabSection>
      <DataTable
        //  Tiêu đề + nút Xem chi tiết ở Kho nằm TRONG thanh công cụ của bảng (`toolbar` / `toolbarEnd`) để cùng một hàng với Tải lại và Cột.
        toolbar={
          <div className="flex min-w-0 flex-[1_1_16rem] flex-wrap items-center gap-x-4 gap-y-0.5">
            {list.length > 0 && (
              <p className="text-sm font-semibold [overflow-wrap:anywhere]">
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
            )}
            <ProductIncomingText productCode={productCode} unit={unit} />
          </div>
        }
        toolbarEnd={
          <Button asChild size="sm" variant="outline">
            <Link to={appRoutes.inventory.stockItem(productCode)}>Xem chi tiết ở Kho</Link>
          </Button>
        }
        //  Khổ điện thoại (thẻ): MỘT hàng gọn thay cho toolbar + toolbarEnd mặc định (duoc-CR-836).
        mobileToolbar={
          <ProductTabHeader
            title={
              list.length > 0 ? (
                <>
                  <span className="text-xs font-normal text-muted-foreground">Tổng tồn</span>{' '}
                  <span className="tabular-nums">{formatQuantity(sum(list))} {unit}</span>
                </>
              ) : (
                'Chưa có tồn'
              )
            }
            subtitle={
              list.length > 0 && (hasOther || (data?.total ?? list.length) > list.length) ? (
                <>
                  {hasOther && <>gồm cả hàng chưa dùng được; dùng được {formatQuantity(sum(usable))} {unit}</>}
                  {hasOther && (data?.total ?? list.length) > list.length && '. '}
                  {(data?.total ?? list.length) > list.length && <>Hiện {list.length} / {data?.total} dòng đầu</>}
                </>
              ) : undefined
            }
            onRefresh={refresh}
            refreshing={isFetching}
            actions={
              <Button asChild size="sm" variant="outline" className={PRODUCT_TAB_PRIMARY_BUTTON_CLASS}>
                <Link to={appRoutes.inventory.stockItem(productCode)}>Xem chi tiết ở Kho</Link>
              </Button>
            }
          >
            <ProductIncomingText productCode={productCode} unit={unit} />
          </ProductTabHeader>
        }
        columns={columns}
        filtersActive={false}
        rows={rows}
        getRowId={(r) => r.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được tồn kho. Thử lại sau."
        emptyMessage={buildScopeNotice(data?.scope_message) ?? 'Mã này hiện không còn tồn ở kho nào.'}
        storageKey="production.product-stock-v2"
        onRefresh={refresh}
        mobileCard={(r) => <StockBalanceCard row={r} showValue={showValue} expiry={<ExpiryText exp={r.exp_date} />} />}
      />
    </ProductTabSection>
  )
}
