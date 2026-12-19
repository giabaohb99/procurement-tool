import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import { cn } from '@/shared/utils/cn'
import type { StockReportChart, StockReportChartItem, StockReportChartPoint } from '../types/stock-report'
import {
  chartNumber,
  formatChartValue,
  seriesColor,
  shortDate,
  stackShares,
  waterfallBars,
} from '../utils/stock-report-chart'

/**
 * Bốn dạng hình dùng chung của báo cáo kho (plan 261219 mục 5.1, 6): thanh chia phần, thanh ngang theo kho, thác, cột theo
 * tuần. Báo cáo mới chỉ cần khai khối `chart` ở máy chủ. Mọi hình có chú thích ghi số (màu xanh lá, vàng dưới mức tương phản
 * 3:1 nên số không chỉ nằm trong hộp rê chuột), một trục mỗi khung, chữ dùng màu chữ.
 */
interface ReportChartViewProps {
  chart: StockReportChart
  /** Bấm một phần (thanh chia phần) hoặc một đoạn (thanh ngang): khóa phần / khóa dãy, và dòng (thanh ngang). */
  onSelect?: (key: string, item?: StockReportChartItem) => void
  /** Bấm một cột tuần (hình `columns`). */
  onPoint?: (point: StockReportChartPoint) => void
  /** Phần đang lọc, tô viền. */
  activeKey?: string
}

export function ReportChartView({ chart, onSelect, onPoint, activeKey }: ReportChartViewProps) {
  if (chart.kind === 'stack_100') return <StackBar chart={chart} onSelect={onSelect} activeKey={activeKey} />
  if (chart.kind === 'bar_h') return <StackedBarH chart={chart} onSelect={onSelect} />
  if (chart.kind === 'waterfall') return <Waterfall chart={chart} />
  return <WeekColumns chart={chart} onPoint={onPoint} />
}

function Legend({ entries }: { entries: { key: string; label: string; color: string; text?: string }[] }) {
  return (
    <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs">
      {entries.map((entry) => (
        <li key={entry.key} className="flex items-center gap-1.5">
          <span aria-hidden className="size-2.5 shrink-0 rounded-sm" style={{ backgroundColor: entry.color }} />
          <span className="text-muted-foreground">{entry.label}</span>
          {entry.text && <span className="font-medium tabular-nums text-foreground">{entry.text}</span>}
        </li>
      ))}
    </ul>
  )
}

/** Nhóm có thứ tự (tuổi tồn): một tông xanh dương, nhạt tới đậm. */
const SEQUENTIAL_OPACITY = [0.4, 0.7, 1]

function StackBar({ chart, onSelect, activeKey }: Omit<ReportChartViewProps, 'onPoint'>) {
  const shares = stackShares(chart.parts ?? [])
  const color = (index: number) => `color-mix(in oklab, var(--chart-1) ${SEQUENTIAL_OPACITY[index % 3] * 100}%, transparent)`
  if (shares.every((entry) => entry.value === 0)) {
    return <p className="py-4 text-sm text-muted-foreground">Chưa có số để vẽ.</p>
  }
  return (
    <div className="space-y-2">
      <div className="flex h-7 w-full gap-0.5 overflow-hidden rounded" role="group" aria-label={chart.title}>
        {shares.map(({ part, value, share }, index) =>
          share > 0 ? (
            <button
              key={part.key}
              type="button"
              disabled={!onSelect}
              onClick={() => onSelect?.(part.key)}
              title={`${part.label}: ${formatChartValue(value, chart.unit)} (${Math.round(share * 100)}%)`}
              aria-label={`${part.label}: ${formatChartValue(value, chart.unit)}`}
              aria-pressed={activeKey === part.key}
              className={cn(
                'h-full min-w-1 first:rounded-l last:rounded-r enabled:cursor-pointer',
                activeKey === part.key && 'ring-2 ring-foreground ring-inset',
              )}
              style={{ width: `${share * 100}%`, backgroundColor: color(index) }}
            />
          ) : null,
        )}
      </div>
      <Legend
        entries={shares.map(({ part, value, share }, index) => ({
          key: part.key,
          label: part.label,
          color: color(index),
          text: `${formatChartValue(value, chart.unit)} · ${Math.round(share * 100)}%`,
        }))}
      />
    </div>
  )
}

const ROW_HEIGHT = 36

function StackedBarH({ chart, onSelect }: Omit<ReportChartViewProps, 'onPoint' | 'activeKey'>) {
  const series = chart.series ?? []
  const items = chart.items ?? []
  const rows = items.map((item) => ({
    label: item.label,
    ...Object.fromEntries(series.map((s) => [s.key, chartNumber(item.values[s.key])])),
  }))
  const totals = series.map((s) => rows.reduce((sum, row) => sum + chartNumber(row[s.key as keyof typeof row]), 0))
  if (!items.length) return <p className="py-4 text-sm text-muted-foreground">Chưa có số để vẽ.</p>
  return (
    <div className="space-y-2">
      <ResponsiveContainer width="100%" height={rows.length * ROW_HEIGHT + 8}>
        <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 12, bottom: 4, left: 0 }} barCategoryGap={8}>
          <XAxis type="number" hide />
          <YAxis
            type="category"
            dataKey="label"
            width="auto"
            tickLine={false}
            axisLine={false}
            tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }}
          />
          <Tooltip
            cursor={{ fill: 'var(--row-hover)' }}
            wrapperStyle={{ outline: 'none' }}
            formatter={(value) => formatChartValue(chartNumber(value), chart.unit)}
          />
          {series.map((s, index) => (
            <Bar
              key={s.key}
              dataKey={s.key}
              name={s.label}
              stackId="stack"
              fill={seriesColor(s.label, index)}
              stroke="var(--card)"
              strokeWidth={1}
              maxBarSize={18}
              cursor={onSelect ? 'pointer' : undefined}
              onClick={(_data, rowIndex) => onSelect?.(s.key, items[rowIndex])}
            />
          ))}
        </BarChart>
      </ResponsiveContainer>
      {series.length > 1 && (
        <Legend
          entries={series.map((s, index) => ({
            key: s.key,
            label: s.label,
            color: seriesColor(s.label, index),
            text: formatChartValue(totals[index], chart.unit),
          }))}
        />
      )}
    </div>
  )
}

function Waterfall({ chart }: { chart: StockReportChart }) {
  const bars = waterfallBars(chart.parts ?? [])
  const fill = (bar: (typeof bars)[number]) =>
    bar.total ? 'var(--muted-foreground)' : bar.key === 'in' ? 'var(--chart-1)' : bar.key === 'out' ? 'var(--chart-2)' : 'var(--chart-neutral)'
  return (
    <div className="space-y-2">
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={bars} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--chart-grid)" />
          <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }} />
          <YAxis
            width="auto"
            tickLine={false}
            axisLine={false}
            tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }}
            tickFormatter={(value: number) => formatChartValue(value, chart.unit)}
          />
          <Tooltip
            cursor={{ fill: 'var(--row-hover)' }}
            wrapperStyle={{ outline: 'none' }}
            content={({ active, payload }) => {
              const bar = active ? (payload?.[0]?.payload as (typeof bars)[number] | undefined) : undefined
              if (!bar) return null
              return (
                <div className="rounded-md border bg-popover px-3 py-2 text-sm shadow-md">
                  <p className="font-semibold tabular-nums">{formatChartValue(bar.value, chart.unit)}</p>
                  <p className="text-xs text-muted-foreground">{bar.label}</p>
                </div>
              )
            }}
          />
          <Bar dataKey="base" stackId="w" fill="transparent" isAnimationActive={false} />
          <Bar dataKey="size" stackId="w" radius={[4, 4, 0, 0]} maxBarSize={40}>
            {bars.map((bar) => (
              <Cell key={bar.key} fill={fill(bar)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      <Legend
        entries={bars.map((bar) => ({
          key: bar.key,
          label: bar.label,
          color: fill(bar),
          text: `${!bar.total && bar.value > 0 ? '+' : ''}${formatChartValue(bar.value, chart.unit)}`,
        }))}
      />
    </div>
  )
}

function WeekColumns({ chart, onPoint }: { chart: StockReportChart; onPoint?: (point: StockReportChartPoint) => void }) {
  const series = chart.series ?? []
  const points = chart.points ?? []
  const rows = points.map((point) => ({ ...point, label: shortDate(point.start) }))
  const totals = series.map((s) => points.reduce((sum, point) => sum + chartNumber(point[s.key]), 0))
  return (
    <div className="space-y-2">
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }} barGap={1}>
          <CartesianGrid vertical={false} stroke="var(--chart-grid)" />
          <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: 'var(--muted-foreground)', fontSize: 11 }} />
          <YAxis width="auto" allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: 'var(--muted-foreground)', fontSize: 12 }} />
          <Tooltip
            cursor={{ fill: 'var(--row-hover)' }}
            wrapperStyle={{ outline: 'none' }}
            labelFormatter={(_label, payload) => {
              const point = payload?.[0]?.payload as StockReportChartPoint | undefined
              return point ? `${shortDate(point.start)} đến ${shortDate(point.end)}` : ''
            }}
          />
          {series.map((s, index) => (
            <Bar
              key={s.key}
              dataKey={s.key}
              name={s.label}
              fill={seriesColor(s.label, index)}
              radius={[4, 4, 0, 0]}
              maxBarSize={10}
              cursor={onPoint ? 'pointer' : undefined}
              onClick={(_data, index_) => onPoint?.(points[index_])}
            />
          ))}
        </BarChart>
      </ResponsiveContainer>
      <Legend
        entries={series.map((s, index) => ({
          key: s.key,
          label: s.label,
          color: seriesColor(s.label, index),
          text: totals[index].toLocaleString('vi-VN'),
        }))}
      />
    </div>
  )
}
