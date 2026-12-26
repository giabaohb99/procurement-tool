import type { KpiTile } from '@/shared/ui/kpi-tiles'
import type { ProductIssueCharts, ProductIssueReport, SameCoreCharts } from '../types/product-report'

const formatCount = (value: number) => value.toLocaleString('vi-VN')
/** Phần trăm một phần trên tổng; phần nhỏ hơn 1% vẫn ghi rõ là có, không làm tròn về 0. */
export function formatShare(part: number, total: number): string {
  if (total <= 0 || part <= 0) return '0%'
  const percent = (part / total) * 100
  if (percent < 1) return 'dưới 1%'
  return `${part < total ? Math.min(99, Math.round(percent)) : 100}%`
}

const TEXT: Record<ProductIssueReport, { ok: string; bad: string }> = {
  readiness: { ok: 'Đủ điều kiện lên đơn', bad: 'Còn thiếu' },
  cleanup: { ok: 'Đã sạch', bad: 'Cần sửa' },
}

export function buildIssueTiles(report: ProductIssueReport, charts?: ProductIssueCharts): KpiTile[] {
  const { scanned = 0, affected = 0, issue_counts: counts = [] } = charts ?? {}
  const ok = scanned - affected
  return [
    { id: 'scanned', value: formatCount(scanned), label: 'Mã đang dùng đã xét' },
    { id: 'ok', value: formatCount(ok), label: `${TEXT[report].ok} (${formatShare(ok, scanned)})` },
    { id: 'affected', value: formatCount(affected), label: `${TEXT[report].bad} (${formatShare(affected, scanned)})`, tone: affected > 0 ? 'bad' : undefined },
    { id: 'single', value: formatCount(counts.find((c) => c.issues === 1)?.count ?? 0), label: 'Chỉ vướng một điều' },
  ]
}

export function buildSameCoreTiles(charts?: SameCoreCharts): KpiTile[] {
  const { cores = 0, shared = 0, top = [] } = charts ?? {}
  return [
    { id: 'cores', value: formatCount(cores), label: 'Ruột đang dùng' },
    { id: 'shared', value: formatCount(shared), label: 'Ruột có từ 2 mã dùng chung' },
    { id: 'single', value: formatCount(cores - shared), label: 'Ruột chỉ một mã dùng' },
    { id: 'max', value: formatCount(top[0]?.count ?? 0), label: 'Mã hàng nhiều nhất trên một ruột' },
  ]
}
