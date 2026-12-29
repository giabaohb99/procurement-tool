import { useSearchParams } from 'react-router-dom'

import type { PermissionEntity } from '@/core/authorization/permission-types'
import { usePermission } from '@/core/authorization/use-permission'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { ProductReportIssueTable } from '../components/product-report-issue-table'
import { ProductReportSameCoreTable } from '../components/product-report-same-core-table'
import { CLEARED_REPORT_URL } from '../hooks/use-product-report-filters'
import type { ProductReportView } from '../types/product-report'

const VIEWS: { key: ProductReportView; label: string; entities: PermissionEntity[]; description: string }[] = [
  { key: 'readiness', label: 'Chưa đủ điều kiện lên đơn', entities: ['product'], description: 'Mã đang dùng còn thiếu gì trước khi lên đơn sản xuất. Bấm từng điều để tới chỗ sửa.' },
  { key: 'cleanup', label: 'Dữ liệu chưa sạch', entities: ['product'], description: 'Mã đang dùng khai thiếu hoặc khai lệch. Bấm từng điều để tới chỗ sửa.' },
  { key: 'same-core', label: 'Các mã cùng ruột', entities: ['bom', 'bom_formula'], description: 'Các định mức đang hiệu lực dùng chung một ruột, để gom đơn phối một mẻ.' },
]

/** Màn *Báo cáo sản phẩm* (duoc-CR-915): ô chọn *Báo cáo đang xem* có ba mục B09, B16, B07 trên `?view=`. Mục nào thiếu quyền thì không hiện; đổi báo cáo là bỏ bộ lọc cũ. */
export function ProductReportPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const views = VIEWS.filter((v) => v.entities.every((entity) => can(entity, 'read')))
  const active = views.find((v) => v.key === searchParams.get('view')) ?? views[0]
  if (!active) return null

  const viewSelect = (
    <Select value={active.key} onValueChange={(key) => setUrl({ ...CLEARED_REPORT_URL, view: key === views[0].key ? null : key })}>
      <SelectTrigger className="h-9 w-full font-medium" aria-label="Báo cáo đang xem"><SelectValue /></SelectTrigger>
      <SelectContent>
        {views.map((v) => <SelectItem key={v.key} value={v.key}>{v.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )

  return (
    <PageContainer>
      {isMobile ? <h1 className="sr-only">Báo cáo sản phẩm</h1> : <PageHeader title="Báo cáo sản phẩm" description={active.description} />}
      {active.key === 'same-core' ? <ProductReportSameCoreTable viewSelect={viewSelect} /> : <ProductReportIssueTable key={active.key} report={active.key} viewSelect={viewSelect} />}
    </PageContainer>
  )
}
