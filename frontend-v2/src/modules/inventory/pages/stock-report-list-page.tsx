import { AlertTriangle, ArrowLeftRight, ArrowRight, Boxes, CalendarClock, ShoppingCart, type LucideIcon } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { Card } from '@/shared/ui/card'
import { ChartCard } from '@/shared/ui/chart'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { StatCard } from '@/shared/ui/stat-card'
import { ReportChartView } from '../components/stock-report-charts'
import { StockReportPicker } from '../components/stock-report-picker'
import { useStockReportOverview } from '../hooks/use-stock-reports'
import type { StockReportChartItem, StockReportChartPoint } from '../types/stock-report'
import { tileText } from '../utils/stock-report-chart'
import { getStockReportPath, getTileReportUrl } from '../utils/stock-report-params'

const TILE_ICONS: Record<string, LucideIcon> = {
  items_in_stock: Boxes,
  reorder: ShoppingCart,
  expiring_lots: CalendarClock,
  defect_scrap: AlertTriangle,
  docs: ArrowLeftRight,
}

/**
 * M6. Màn Báo cáo kho (bao-CR-810, plan `doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 4): chưa chọn báo cáo
 * thì là trang tổng quan kiểu Trang chủ (năm ô số, ba biểu đồ); chọn mẫu báo cáo ở ô đầu màn (tìm, nhóm, ghim). Bấm ô số, cột
 * tuần hay kho trên hình là mở báo cáo chi tiết tương ứng.
 */
export function StockReportListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { data, isLoading, isError, error } = useStockReportOverview()
  const charts = data?.charts ?? []

  //  Cột tuần mở đúng báo cáo của hình (KB03 Xuất nhập tồn, soát dev 21/12), lọc sẵn tuần đó.
  const openWeek = (report: string) => (point: StockReportChartPoint) =>
    navigate(`${getStockReportPath(report)}?date_from=${point.start}&date_to=${point.end}`)
  const openSite = (_key: string, item?: StockReportChartItem) => {
    if (item?.site_id && can('warehouse', 'read')) navigate(appRoutes.inventory.warehouseDetail(item.site_id))
  }

  return (
    <PageContainer className="space-y-4">
      <PageHeader
        title="Báo cáo kho"
        description={<span className="max-md:hidden">Tổng quan kho; chọn mẫu báo cáo để xem chi tiết, lọc và xuất Excel.</span>}
        actions={
          <>
            <HelpArticleButton article="stockReport" />
            <StockReportPicker />
          </>
        }
      />
      {isError && <Card className="p-4 text-sm text-destructive">{extractErrorMessage(error)}</Card>}
      {/*  Năm ô (thêm *Lô sắp hết hạn*, đối chiếu vòng 2 mục B11): một hàng chỉ từ 1280, dưới đó ba ô một hàng. */}
      <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-5">
        {isLoading &&
          Array.from({ length: 5 }, (_, index) => <StatCard key={index} icon={Boxes} label="" value="" loading />)}
        {(data?.tiles ?? []).map((tile) => (
          <StatCard
            key={tile.key}
            icon={TILE_ICONS[tile.key] ?? Boxes}
            label={tile.label}
            value={tileText(tile)}
            hint={tile.hint}
            tone={tile.tone}
            to={getTileReportUrl(tile)}
            className={tile.kind === 'money' ? 'max-sm:col-span-2' : undefined}
          />
        ))}
      </div>
      {/* Ba thẻ một hàng chỉ từ 1280: ở 1024 mỗi thẻ còn khoảng 245px, thanh ngang không còn chỗ (N16, soát 21/12/2026). */}
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {isLoading &&
          Array.from({ length: 3 }, (_, index) => <ChartCard key={index} title="Đang tải" loading>
              {null}
            </ChartCard>)}
        {charts.map((chart) => {
          const empty = chart.kind === 'columns' ? !(chart.points ?? []).length : !(chart.items ?? []).length
          return (
            <ChartCard key={chart.key} title={chart.title} description={chart.hint} isEmpty={empty}>
              <div className="flex flex-1 flex-col gap-3">
                <ReportChartView
                  chart={chart}
                  onPoint={chart.kind === 'columns' && chart.report ? openWeek(chart.report) : undefined}
                  onSelect={chart.kind === 'bar_h' ? openSite : undefined}
                />
                {chart.report && (
                  <Link
                    to={
                      chart.kind === 'columns' && data?.date_from && data.date_to
                        ? `${getStockReportPath(chart.report)}?date_from=${data.date_from}&date_to=${data.date_to}`
                        : getStockReportPath(chart.report)
                    }
                    className="mt-auto inline-flex items-center gap-1 self-end text-xs font-medium text-primary hover:underline"
                  >
                    Mở báo cáo {chart.report}
                    <ArrowRight className="size-3.5" />
                  </Link>
                )}
              </div>
            </ChartCard>
          )
        })}
      </div>
    </PageContainer>
  )
}
