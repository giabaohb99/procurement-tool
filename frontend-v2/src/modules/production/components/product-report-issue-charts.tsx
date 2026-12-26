import { ColumnChart } from '@/shared/ui/column-chart'
import type { ProductIssueReport, ProductIssueResult } from '../types/product-report'
import { ProductReportBarList } from './product-report-bar-list'
import { ProductReportChartCard } from './product-report-layout'

const ISSUE_TITLE: Record<ProductIssueReport, string> = { readiness: 'Còn thiếu gì', cleanup: 'Cần sửa gì' }
const formatCount = (value: number) => value.toLocaleString('vi-VN')

interface ProductReportIssueChartsProps {
  report: ProductIssueReport
  data: Pick<ProductIssueResult, 'charts' | 'summary'>
  selected: string[]
  onToggle: (key: string) => void
  onSelectMany: (keys: string[]) => void
}

/**
 * Phần biểu đồ của hai báo cáo điều thiếu (duoc-CR-915). Bấm một cột ở *Còn thiếu gì* hay *Bộ phận xử lý* là lọc bảng bên dưới; số trên
 * biểu đồ không đổi theo cột đang bấm. Một mã thiếu nhiều điều thì được đếm ở nhiều cột, nên tổng các cột lớn hơn số mã.
 */
export function ProductReportIssueCharts({ report, data: { charts, summary }, selected, onToggle, onSelectMany }: ProductReportIssueChartsProps) {
  if (charts.affected === 0) return null
  const issues = summary.filter((s) => s.count > 0 || selected.includes(s.key)).sort((a, b) => b.count - a.count)
  const keysOf = (department: string) => issues.filter((s) => s.department === department).map((s) => s.key)
  const departments = charts.departments.filter((d) => d.count > 0).sort((a, b) => b.count - a.count)
  const pickedDepartments = departments.map((d) => d.name).filter((name) => {
    const keys = keysOf(name)
    return keys.length === selected.length && keys.every((k) => selected.includes(k))
  })
  return (
    <div className="grid gap-3 md:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]">
      <ProductReportChartCard title={ISSUE_TITLE[report]} className={departments.length > 1 ? 'md:row-span-2' : undefined}>
        <ProductReportBarList selected={selected} onSelect={onToggle}
          bars={issues.map((s) => ({ key: s.key, label: s.label, value: s.count, title: `Bộ phận xử lý: ${s.department}` }))} />
        <p className="mt-auto text-xs text-muted-foreground">Bấm một cột để lọc danh sách bên dưới.</p>
      </ProductReportChartCard>
      {departments.length > 1 && (
        <ProductReportChartCard title="Bộ phận xử lý">
          <ProductReportBarList selected={pickedDepartments} onSelect={(name) => onSelectMany(pickedDepartments.includes(name) ? [] : keysOf(name))}
            bars={departments.map((d) => ({ key: d.name, label: d.name, value: d.count }))} />
        </ProductReportChartCard>
      )}
      <ProductReportChartCard title="Mỗi mã vướng mấy điều">
        <ColumnChart height={170} unit="mã" formatValue={formatCount} data={charts.issue_counts.map((c) => ({ label: `${c.issues} điều`, value: c.count }))} />
      </ProductReportChartCard>
    </div>
  )
}
