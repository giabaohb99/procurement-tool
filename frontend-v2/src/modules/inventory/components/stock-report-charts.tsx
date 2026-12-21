import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import { cn } from '@/shared/utils/cn'
import type { StockReportChart, StockReportChartItem, StockReportChartPoint } from '../types/stock-report'
import { BarEndLabel } from './bar-end-label'
import {
  bucketLabel,
  bucketTitle,
  categoryAxisWidth,
  endLabelSpace,
  chartNumber,
  endLabelKey,
  formatChartExact,
  formatChartValue,
  narrowValueTicks,
  seriesColor,
  stackedBarRows,
  stackShares,
} from '../utils/stock-report-chart'

/**
 * Ba dạng hình dùng chung của báo cáo kho (plan 261219 mục 5.1, 6; soát Báo cáo kho 21/12/2026): thanh chia phần, thanh ngang
 * theo kho, cột đôi theo thời gian. Không thác nước, không cột lơ lửng; trục số đứng từ 0, ghi đơn vị (*tr đ*), rê chuột hiện số
 * đủ. Tắt hiệu ứng mọc dần: nhãn tổng cuối thanh chỉ hiện khi hiệu ứng chạy xong, trang chạy nền (tab ẩn, in, chụp màn) thì
 * không bao giờ xong nên thanh ngắn và mất nhãn (soát dev 21/12). Báo cáo mới chỉ cần khai khối `chart` ở máy chủ. Mọi hình có chú giải ghi số (màu xanh lá, vàng dưới mức tương phản 3:1
 * nên số không chỉ nằm trong hộp rê chuột), chữ dùng màu chữ.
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
  return <TimeColumns chart={chart} onPoint={onPoint} />
}

interface LegendEntry {
  key: string
  label: string
  color: string
  text?: string
  /** Dòng phụ dưới nhãn (mốc ngày của nhóm tuổi tồn). */
  hint?: string
}

function Legend({ entries }: { entries: LegendEntry[] }) {
  return (
    <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs">
      {entries.map((entry) => (
        <li key={entry.key} className="flex items-start gap-1.5">
          <span aria-hidden className="mt-0.5 size-2.5 shrink-0 rounded-sm" style={{ backgroundColor: entry.color }} />
          <span className="flex flex-col">
            <span>
              <span className="text-muted-foreground">{entry.label}</span>
              {entry.text && <span className="ml-1.5 font-medium tabular-nums text-foreground">{entry.text}</span>}
            </span>
            {entry.hint && <span className="text-muted-foreground">{entry.hint}</span>}
          </span>
        </li>
      ))}
    </ul>
  )
}

const AXIS_TICK = { fill: 'var(--muted-foreground)', fontSize: 12 }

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
          hint: part.hint,
        }))}
      />
    </div>
  )
}

const ROW_HEIGHT = 34

/**
 * Thanh ngang theo kho (KB15, KB16, trang tổng quan): máy chủ đã xếp lớn tới nhỏ và gom phần dư vào *Khác*. Mỗi phần một màu,
 * cuối thanh ghi tổng, trục số đứng từ 0 có đơn vị; nhiều dãy thì có chú giải ghi tổng từng dãy.
 */
function StackedBarH({ chart, onSelect }: Omit<ReportChartViewProps, 'onPoint' | 'activeKey'>) {
  const [chartWidth, setChartWidth] = useState(0)
  const series = chart.series ?? []
  const items = chart.items ?? []
  const rows = stackedBarRows(items, series)
  const totals = series.map((s) => rows.reduce((sum, row) => sum + chartNumber(row[s.key]), 0))
  if (!items.length) return <p className="py-4 text-sm text-muted-foreground">Chưa có số để vẽ.</p>
  const endText = (value: unknown) => formatChartValue(chartNumber(value), chart.unit)
  const rightSpace = endLabelSpace(
    rows.flatMap((row) => series.map((s) => row[endLabelKey(s.key)])).filter((v) => v != null).map(endText),
  )
  const axisWidth = categoryAxisWidth(items.map((item) => item.label))
  const maxTotal = Math.max(0, ...rows.map((row) => series.reduce((sum, s) => sum + chartNumber(row[s.key]), 0)))
  const ticks = narrowValueTicks(maxTotal, chartWidth - axisWidth - rightSpace)
  return (
    <div className="space-y-2">
      <ResponsiveContainer
        width="100%"
        height={rows.length * ROW_HEIGHT + 32}
        onResize={(width) => setChartWidth(width)}
      >
        <BarChart
          data={rows}
          layout="vertical"
          margin={{ top: 4, right: rightSpace, bottom: 4, left: 0 }}
          barCategoryGap={6}
        >
          <CartesianGrid horizontal={false} stroke="var(--chart-grid)" />
          <XAxis
            type="number"
            domain={ticks ? [0, ticks[ticks.length - 1]] : [0, 'auto']}
            ticks={ticks}
            interval={ticks ? 0 : undefined}
            tickLine={false}
            axisLine={false}
            tick={AXIS_TICK}
            tickFormatter={(value: number) => formatChartValue(value, chart.unit)}
            minTickGap={24}
          />
          <YAxis
            type="category"
            dataKey="label"
            width={axisWidth}
            tickLine={false}
            axisLine={false}
            tick={AXIS_TICK}
            interval={0}
          />
          <Tooltip
            cursor={{ fill: 'var(--row-hover)' }}
            wrapperStyle={{ outline: 'none' }}
            formatter={(value, name) => [formatChartExact(chartNumber(value), chart.unit), name]}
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
              maxBarSize={22}
              isAnimationActive={false}
              cursor={onSelect ? 'pointer' : undefined}
              onClick={(_data, rowIndex) => onSelect?.(s.key, items[rowIndex])}
            >
              <LabelList
                dataKey={endLabelKey(s.key)}
                content={(props) => (
                  <BarEndLabel
                    x={props.x}
                    y={props.y}
                    width={props.width}
                    height={props.height}
                    value={props.value}
                    format={endText}
                  />
                )}
              />
            </Bar>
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

/**
 * Cột đôi theo thời gian (KB03: giá trị nhập, xuất theo ngày / tuần / tháng; trang tổng quan: số phiếu theo tuần). Các dãy
 * đứng cạnh nhau, không chồng; trục đứng từ 0. Bấm một cột gọi `onPoint` (trang tổng quan mở KB03 đúng tuần đó).
 */
function TimeColumns({ chart, onPoint }: { chart: StockReportChart; onPoint?: (point: StockReportChartPoint) => void }) {
  const series = chart.series ?? []
  const points = chart.points ?? []
  const bucket = chart.bucket ?? 'week'
  const rows = points.map((point) => ({ ...point, label: bucketLabel(point.start, bucket) }))
  const totals = series.map((s) => points.reduce((sum, point) => sum + chartNumber(point[s.key]), 0))
  const money = chart.unit === 'money'
  return (
    <div className="space-y-2">
      <ResponsiveContainer width="100%" height={money ? 220 : 200}>
        <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: 0 }} barGap={2}>
          <CartesianGrid vertical={false} stroke="var(--chart-grid)" />
          <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ ...AXIS_TICK, fontSize: 11 }} minTickGap={8} />
          <YAxis
            width="auto"
            domain={[0, 'auto']}
            allowDecimals={false}
            tickLine={false}
            axisLine={false}
            tick={AXIS_TICK}
            tickFormatter={(value: number) => formatChartValue(value, chart.unit)}
          />
          <Tooltip
            cursor={{ fill: 'var(--row-hover)' }}
            wrapperStyle={{ outline: 'none' }}
            labelFormatter={(_label, payload) => {
              const point = payload?.[0]?.payload as StockReportChartPoint | undefined
              return point ? bucketTitle(point.start, point.end, bucket) : ''
            }}
            formatter={(value, name) => [formatChartExact(chartNumber(value), chart.unit), name]}
          />
          {series.map((s, index) => (
            <Bar
              key={s.key}
              dataKey={s.key}
              name={s.label}
              fill={seriesColor(s.label, index)}
              radius={[3, 3, 0, 0]}
              maxBarSize={money ? 28 : 10}
              isAnimationActive={false}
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
          text: formatChartValue(totals[index], chart.unit),
        }))}
      />
    </div>
  )
}
