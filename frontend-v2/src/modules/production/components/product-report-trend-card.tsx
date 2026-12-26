import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import { cn } from '@/shared/utils/cn'
import { useProductReportTrend } from '../hooks/use-product-reports'
import type { ProductIssueReport } from '../types/product-report'
import type { ProductReportTrendPoint } from '../types/product-report-trend'
import { describeChange, formatShortDay } from '../utils/product-report-trend'
import { ProductReportChartCard } from './product-report-layout'

const TITLE: Record<ProductIssueReport, string> = { readiness: 'Số mã còn thiếu theo ngày', cleanup: 'Số mã cần sửa theo ngày' }
const TICK = { fill: 'var(--muted-foreground)', fontSize: 11 }
const TONE = { good: 'text-emerald-700 dark:text-emerald-400', bad: 'text-red-700 dark:text-red-400', same: 'text-muted-foreground' } as const
const formatCount = (value: number) => value.toLocaleString('vi-VN')

function TrendTooltip({ active, payload }: { active?: boolean; payload?: { payload?: ProductReportTrendPoint }[] }) {
  const point = payload?.[0]?.payload
  if (!active || !point) return null
  return (
    <div className="rounded-md border bg-popover px-3 py-2 text-xs text-popover-foreground shadow-md">
      <div className="font-medium">{formatShortDay(point.day)}</div>
      <div>{formatCount(point.affected)} trên {formatCount(point.scanned)} mã</div>
    </div>
  )
}

/**
 * Đường số mã còn vướng trong 90 ngày gần nhất (duoc-CR-916), nhìn vào biết việc bổ sung dữ liệu có tiến triển không. Số ghi mỗi đêm nên
 * không theo ô tìm và ô thương hiệu, chỉ theo loại mã. Trục đứng không bắt đầu từ 0 để thấy được thay đổi nhỏ; số thật ghi ở trục.
 */
export function ProductReportTrendCard({ report, role }: { report: ProductIssueReport; role?: number }) {
  const { data } = useProductReportTrend(report, role)
  if (!data?.available) return null
  const { points } = data
  const change = describeChange(points)
  return (
    <ProductReportChartCard title={TITLE[report]}>
      {change ? (
        <>
          <p className={cn('text-sm font-medium', TONE[change.tone])}>{change.text}</p>
          <ResponsiveContainer width="100%" height={170}>
            <LineChart data={points} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
              <CartesianGrid vertical={false} stroke="var(--chart-grid)" />
              <XAxis dataKey="day" tickFormatter={formatShortDay} tickLine={false} axisLine={false} minTickGap={24} tick={TICK} />
              <YAxis width="auto" domain={['auto', 'auto']} allowDecimals={false} tickFormatter={formatCount} tickLine={false} axisLine={false} tick={TICK} />
              <Tooltip content={<TrendTooltip />} wrapperStyle={{ outline: 'none' }} />
              <Line dataKey="affected" stroke="var(--chart-1)" strokeWidth={2} dot={points.length <= 31 ? { r: 3 } : false} activeDot={{ r: 5 }} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
          <p className="text-xs text-muted-foreground">Máy ghi số lúc 5 giờ sáng mỗi ngày, tính cho mọi thương hiệu.</p>
        </>
      ) : (
        <p className="text-sm text-muted-foreground">
          {points.length === 1 ? `Đã ghi số ngày ${formatShortDay(points[0].day)}. Từ ngày thứ hai sẽ có đường để so.` : 'Máy bắt đầu ghi số từ 5 giờ sáng mai. Có từ hai ngày sẽ hiện đường.'}
        </p>
      )}
    </ProductReportChartCard>
  )
}
