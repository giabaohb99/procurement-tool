import { useStockReportView } from '../hooks/use-stock-report-view'
import { LEDGER_REPORT_CODE } from '../utils/stock-report-params'
import { StockReportExportButton, StockReportTable } from './stock-report-table'

/** Tiền tố tham số trên đường dẫn của sổ giao dịch trong tab, tách khỏi bảng tồn và bảng phiếu cùng trang. */
const LEDGER_TAB_PARAM_PREFIX = 'ledger.'

/**
 * Tab Sổ giao dịch của màn chi tiết kho: báo cáo KB02 dùng chung với màn Sổ giao dịch (M5), khóa sẵn kho này (kho tổng thì
 * máy chủ cộng các kho con). Các ô lọc khác (khoảng ngày, mã, thương hiệu...) giữ nguyên như màn gốc.
 */
export function WarehouseLedgerTab({ warehouseId }: { warehouseId: number }) {
  const view = useStockReportView(LEDGER_REPORT_CODE, {
    paramPrefix: LEDGER_TAB_PARAM_PREFIX,
    fixedWarehouseId: warehouseId,
  })
  return (
    <StockReportTable
      view={view}
      storageKey="inventory.warehouse-tab.ledger"
      toolbarExtra={<StockReportExportButton view={view} />}
    />
  )
}
