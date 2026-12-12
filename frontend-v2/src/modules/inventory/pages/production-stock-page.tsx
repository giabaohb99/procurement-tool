import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { StockBalanceTable } from '../components/stock-balance-table'

/**
 * M4. Tồn kho theo sổ kho sản xuất (bao-CR-810, mục 7 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`, báo cáo KB01).
 *
 * Phần bảng dùng chung với tab Tồn kho của màn chi tiết kho — xem `StockBalanceTable`. Chọn kho tổng thì máy chủ cộng mọi
 * kho con.
 */
export function ProductionStockPage() {
  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Tồn kho"
        description={<span className="max-md:hidden">Tồn hiện tại theo sổ kho sản xuất: kho, mã, thương hiệu, tình trạng.</span>}
      />
      <StockBalanceTable fillHeight />
    </PageContainer>
  )
}
