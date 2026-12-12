import { ChevronRight, FileBarChart } from 'lucide-react'
import { Link } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Skeleton } from '@/shared/ui/skeleton'
import { useStockReports } from '../hooks/use-stock-reports'
import { getStockReportPath } from '../utils/stock-report-params'

/**
 * M6. Danh sách báo cáo kho (bao-CR-810, mục 8 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`): mỗi báo cáo một thẻ
 * (tên, mô tả), bấm vào mở báo cáo. Danh sách do máy chủ trả, gồm báo cáo người xem được mở.
 */
export function StockReportListPage() {
  const { data, isLoading, isError, error } = useStockReports()
  const items = data?.items ?? []

  return (
    <PageContainer>
      <PageHeader
        title="Báo cáo kho"
        description={<span className="max-md:hidden">Báo cáo theo sổ kho sản xuất; mỗi báo cáo lọc được và xuất Excel.</span>}
      />
      {isLoading && (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 6 }, (_, index) => (
            <Skeleton key={index} className="h-24" />
          ))}
        </div>
      )}
      {isError && (
        <Card className="p-4 text-sm text-destructive">{extractErrorMessage(error)}</Card>
      )}
      {data && items.length === 0 && (
        <Card className="p-4 text-sm text-muted-foreground">Chưa có báo cáo kho nào bạn được xem.</Card>
      )}
      {items.length > 0 && (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {items.map((report) => (
            <Link
              key={report.code}
              to={getStockReportPath(report.code)}
              className="group rounded-xl focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
            >
              <Card className="flex h-full flex-row items-start gap-3 p-4 transition-colors group-hover:bg-accent/50">
                <FileBarChart className="mt-0.5 size-5 shrink-0 text-muted-foreground" />
                <div className="min-w-0 flex-1">
                  <div className="font-semibold">{report.title}</div>
                  {report.description && <p className="mt-1 text-sm text-muted-foreground">{report.description}</p>}
                </div>
                <ChevronRight className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
              </Card>
            </Link>
          ))}
        </div>
      )}
    </PageContainer>
  )
}
