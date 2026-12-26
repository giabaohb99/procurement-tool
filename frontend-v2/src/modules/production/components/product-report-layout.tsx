import type { ReactNode } from 'react'

import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Card } from '@/shared/ui/card'
import { KpiTiles, type KpiTile } from '@/shared/ui/kpi-tiles'
import { cn } from '@/shared/utils/cn'

interface ProductReportLayoutProps {
  /** Ô chọn báo cáo đang xem. */
  viewSelect: ReactNode
  /** Ô tìm và bộ lọc màn rộng: áp cho cả ô số, biểu đồ lẫn danh sách. */
  filters: ReactNode
  /** Thanh công cụ gọn của điện thoại, thay cho `filters`. */
  mobileToolbar: ReactNode
  tiles: KpiTile[]
  loading: boolean
  charts: ReactNode
  /** Bảng danh sách. */
  children: ReactNode
}

/** Bố cục các báo cáo sản phẩm (duoc-CR-915), cùng kiểu trang chi tiết một mã tồn kho: bộ lọc, dải ô số, từng biểu đồ một thẻ, rồi danh sách. */
export function ProductReportLayout({ viewSelect, filters, mobileToolbar, tiles, loading, charts, children }: ProductReportLayoutProps) {
  const isMobile = useIsMobile()
  return (
    <div className="space-y-3">
      {isMobile ? (
        <>
          {viewSelect}
          {mobileToolbar}
        </>
      ) : (
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-muted-foreground">Đang xem</span>
          <div className="w-60">{viewSelect}</div>
          {filters}
        </div>
      )}
      <KpiTiles tiles={tiles} loading={loading} />
      {charts}
      <Card className="p-4 max-md:p-3">{children}</Card>
    </div>
  )
}

/** Một biểu đồ một thẻ, tiêu đề nhỏ ở đầu. */
export function ProductReportChartCard({ title, className, children }: { title: string; className?: string; children: ReactNode }) {
  return (
    <Card role="region" aria-label={title} className={cn('min-w-0 gap-3 p-4', className)}>
      <h3 className="text-sm font-semibold">{title}</h3>
      {children}
    </Card>
  )
}
