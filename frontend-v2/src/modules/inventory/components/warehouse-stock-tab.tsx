import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Card } from '@/shared/ui/card'
import type { Warehouse } from '../types/warehouse'
import { StockBalanceTable } from './stock-balance-table'

/** Tiền tố tham số trên đường dẫn của bảng tồn trong tab, tách khỏi bảng phiếu và sổ giao dịch cùng trang. */
const STOCK_TAB_PARAM_PREFIX = 'stock.'

/**
 * Tab Tồn kho của màn chi tiết kho.
 *
 * Kho dùng sổ kho sản xuất (hoặc kho tổng: máy chủ cộng mọi kho con) thì bày bảng tồn dùng chung với màn Tồn kho, khóa sẵn
 * kho này. Kho chưa bật sổ kho thì sổ không có dòng nào của kho đó: nói rõ lý do và dẫn sang màn tồn theo Thu mua lọc sẵn
 * mã kho, thay vì bày một bảng rỗng dễ đọc nhầm là kho hết hàng.
 */
export function WarehouseStockTab({ warehouse }: { warehouse: Warehouse }) {
  if (warehouse.is_group || warehouse.uses_stock_ledger) {
    return (
      <StockBalanceTable
        warehouseId={warehouse.id}
        paramPrefix={STOCK_TAB_PARAM_PREFIX}
        storageKey="inventory.warehouse-tab.stock"
      />
    )
  }

  const legacyStockUrl = `${appRoutes.inventory.stock}?${new URLSearchParams({ warehouse_code: warehouse.code }).toString()}`
  return (
    <Card className="space-y-2 p-6 text-sm">
      <p>Kho này chưa dùng sổ kho sản xuất nên chưa có tồn theo sổ kho.</p>
      {/*  Tab chỉ hiện với người có `inventory.read` khi kho chưa bật sổ kho (`showWhen` trong `warehouse-crud.tsx`). */}
      <p className="text-muted-foreground">
        Tồn do nhận hàng Thu mua ghi vào nằm ở màn{' '}
        <Link to={legacyStockUrl} className="font-medium text-primary hover:underline">
          Tồn theo Thu mua
        </Link>
        .
      </p>
    </Card>
  )
}
