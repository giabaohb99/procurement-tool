import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { helpCenterBase } from '@/modules/inventory/config/help-articles'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { StockDocCreateMenu } from '../components/stock-doc-create-menu'
import { StockDocTable } from '../components/stock-doc-table'

/**
 * M1. Danh sách phiếu kho (bao-CR-810, mục 4 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`).
 *
 * Phần bảng dùng chung với tab Phiếu kho của màn chi tiết kho — xem `StockDocTable`. Chưa làm: nút *Lập phiếu nhập từ đơn
 * mua hàng* (M3), *In*, *Xuất Excel*.
 */
export function StockDocListPage() {
  const { can } = usePermission()
  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Phiếu kho"
        description={
          <span className="max-md:hidden">Phiếu nhập, xuất, chuyển, điều chỉnh của sổ kho sản xuất.</span>
        }
        //  Không có quyền lập thì không đưa gì vào ô nút: phần tử rỗng vẫn dựng khung bao của PageHeader.
        actions={
          helpCenterBase() || can('stock_doc', 'create') ? (
            <>
              <HelpArticleButton article="stockDoc" />
              {can('stock_doc', 'create') && <StockDocCreateMenu className="max-md:flex-1" />}
            </>
          ) : undefined
        }
      />
      <StockDocTable fillHeight />
    </PageContainer>
  )
}
