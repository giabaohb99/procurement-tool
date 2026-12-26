import type { SameCoreCharts } from '../types/product-report'
import { ProductReportBarList } from './product-report-bar-list'
import { ProductReportChartCard } from './product-report-layout'

interface ProductReportSameCoreChartsProps {
  charts: SameCoreCharts
  /** Id mã đang lọc ở ô *Cùng ruột với mã*. */
  selectedId: string
  onSelect: (coreId: string | null) => void
}

/** Biểu đồ tab *Các mã cùng ruột*: ruột nào nuôi nhiều mã nhất. Bấm một ruột là lọc bảng bên dưới. */
export function ProductReportSameCoreCharts({ charts, selectedId, onSelect }: ProductReportSameCoreChartsProps) {
  if (charts.cores === 0) return null
  return (
    <ProductReportChartCard title="Ruột có nhiều mã hàng dùng nhất">
      <ProductReportBarList selected={charts.top.some((c) => String(c.core_id) === selectedId) ? [selectedId] : []}
        onSelect={(id) => onSelect(id === selectedId ? null : id)}
        bars={charts.top.map((c) => ({ key: String(c.core_id), label: `${c.code} · ${c.name}`, value: c.count, title: `${c.count.toLocaleString('vi-VN')} mã hàng dùng ruột ${c.code}` }))} />
      <p className="text-xs text-muted-foreground">Bấm một cột để lọc danh sách bên dưới.</p>
    </ProductReportChartCard>
  )
}
