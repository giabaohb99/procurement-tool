import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatQuantity } from '@/shared/utils/format-money'
import { useStockItemFlow } from '../hooks/use-stock-matrix'
import type { StockItemFlowPoint } from '../types/stock-item-flow'
import { chartNumber, shortDate } from '../utils/stock-report-chart'
import { DEFAULT_FLOW_PRESET, FLOW_PRESETS, flowRange, isFlowPreset } from '../utils/stock-item-flow'

interface StockItemFlowCardProps {
  productCode: string
  /** Id mã để mở Sổ giao dịch lọc sẵn; chưa có (đang tải) thì cột không bấm được. */
  productId?: number
  siteId?: number
  companyId?: number
  /** 0 = hàng chưa có thương hiệu; vắng là mọi thương hiệu. */
  brandId?: number
}

interface FlowRow {
  label: string
  point: StockItemFlowPoint
  in: number
  out: number
  end: number
}

const qty = (value: number) => formatQuantity(value) || '0'

/**
 * Khối *Hàng vào ra* ở chi tiết một mã (bao-CR-810, plan `doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 3).
 *
 * Hai khung chung trục ngày: trên là đường tồn cuối mỗi cột, dưới là cột nhập hướng lên, cột xuất hướng xuống. Không vẽ chung
 * một khung (tồn lớn gấp nhiều lần lượng vào ra một tuần), không dùng hai trục dọc. Bấm một cột mở Sổ giao dịch (KB02) lọc
 * sẵn mã, kho, khoảng ngày của cột. Khoảng mặc định 90 ngày gần nhất (Q1), nằm trên đường dẫn.
 */
export function StockItemFlowCard({ productCode, productId, siteId, companyId, brandId }: StockItemFlowCardProps) {
  const navigate = useNavigate()
  const [rawPreset] = useUrlParamState('vr', DEFAULT_FLOW_PRESET)
  const [customFrom] = useUrlParamState('vr_tu', '')
  const [customTo] = useUrlParamState('vr_den', '')
  const setUrlParams = useSetUrlParams()
  const preset = isFlowPreset(rawPreset) ? rawPreset : DEFAULT_FLOW_PRESET
  const range = useMemo(() => flowRange(preset, new Date(), customFrom, customTo), [preset, customFrom, customTo])
  const { data, isLoading, error } = useStockItemFlow(productCode, {
    ...(siteId ? { site_id: siteId } : {}),
    ...(companyId ? { company_id: companyId } : {}),
    ...(brandId !== undefined ? { brand_id: brandId } : {}),
    date_from: range.from,
    date_to: range.to,
  })

  const rows: FlowRow[] = (data?.points ?? []).map((point) => ({
    label: shortDate(point.start),
    point,
    in: chartNumber(point.in_qty),
    out: -chartNumber(point.out_qty),
    end: chartNumber(point.end_qty),
  }))
  const moved = rows.some((row) => row.in !== 0 || row.out !== 0)
  const unit = data?.unit_name ? ` ${data.unit_name}` : ''
  const closing = chartNumber(data?.closing_qty)

  const openLedger = (point: StockItemFlowPoint) => {
    if (!productId) return
    const params = new URLSearchParams({ date_from: point.start, date_to: point.end, product_id: String(productId) })
    if (siteId) params.set('warehouse_id', String(siteId))
    navigate(`${appRoutes.inventory.ledger}?${params.toString()}`)
  }
  const choosePreset = (key: string) =>
    setUrlParams({ vr: key === DEFAULT_FLOW_PRESET ? null : key, ...(key === 'custom' ? {} : { vr_tu: null, vr_den: null }) })

  return (
    <Card className="mt-3 gap-3 p-4">
      <div className="flex flex-wrap items-center gap-2">
        <b className="text-sm">Hàng vào ra</b>
        <span className="flex-1" />
        <div className="flex flex-wrap gap-1" role="group" aria-label="Khoảng xem">
          {FLOW_PRESETS.map((item) => (
            <Button
              key={item.key}
              type="button"
              size="sm"
              variant={preset === item.key ? 'default' : 'outline'}
              aria-pressed={preset === item.key}
              onClick={() => choosePreset(item.key)}
            >
              {item.label}
            </Button>
          ))}
        </div>
        {preset === 'custom' && (
          <DateRangePicker
            from={customFrom}
            to={customTo}
            onChange={(from, to) => setUrlParams({ vr: 'custom', vr_tu: from || null, vr_den: to || null })}
            placeholder="Chọn khoảng ngày..."
          />
        )}
      </div>

      {error ? (
        <p className="text-sm text-destructive">{extractErrorMessage(error)}</p>
      ) : isLoading || !data ? (
        <Skeleton className="h-56 w-full" />
      ) : !moved ? (
        <p className="py-4 text-sm text-muted-foreground">
          Mã này không vào ra trong khoảng đã chọn; tồn giữ ở {qty(closing)}
          {unit}.
        </p>
      ) : (
        <>
          <div className="overflow-x-auto">
            <div className="min-w-[36rem] space-y-1">
              <p className="text-xs text-muted-foreground">Tồn cuối mỗi {data.bucket === 'week' ? 'tuần' : 'tháng'}</p>
              <ResponsiveContainer width="100%" height={130}>
                <LineChart data={rows} syncId="item-flow" margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
                  <CartesianGrid vertical={false} stroke="var(--chart-grid)" />
                  <XAxis dataKey="label" hide />
                  <YAxis width={56} tickLine={false} axisLine={false} tick={{ fill: 'var(--muted-foreground)', fontSize: 11 }} />
                  <Tooltip content={<FlowTooltip unit={unit} />} wrapperStyle={{ outline: 'none' }} />
                  <Line dataKey="end" name="Tồn cuối" stroke="var(--foreground)" strokeWidth={2} dot={{ r: 2 }} isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
              <p className="text-xs text-muted-foreground">Nhập (lên) và xuất (xuống)</p>
              <ResponsiveContainer width="100%" height={150}>
                <BarChart data={rows} syncId="item-flow" stackOffset="sign" margin={{ top: 4, right: 8, bottom: 0, left: 0 }}>
                  <CartesianGrid vertical={false} stroke="var(--chart-grid)" />
                  <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: 'var(--muted-foreground)', fontSize: 11 }} />
                  <YAxis
                    width={56}
                    tickLine={false}
                    axisLine={false}
                    tick={{ fill: 'var(--muted-foreground)', fontSize: 11 }}
                    //  Cột xuất nằm dưới số 0: trục ghi dấu trừ cho rõ (soát dev 21/12).
                    tickFormatter={(value: number) => (value < 0 ? `-${qty(-value)}` : qty(value))}
                  />
                  <ReferenceLine y={0} stroke="var(--border)" />
                  <Tooltip content={<FlowTooltip unit={unit} />} cursor={{ fill: 'var(--row-hover)' }} wrapperStyle={{ outline: 'none' }} />
                  {(['in', 'out'] as const).map((key) => (
                    <Bar
                      key={key}
                      dataKey={key}
                      name={key === 'in' ? 'Nhập' : 'Xuất'}
                      stackId="flow"
                      fill={key === 'in' ? 'var(--chart-1)' : 'var(--chart-2)'}
                      radius={key === 'in' ? [4, 4, 0, 0] : [0, 0, 4, 4]}
                      maxBarSize={24}
                      cursor={productId ? 'pointer' : undefined}
                      onClick={(_value, index) => openLedger(rows[index].point)}
                    />
                  ))}
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs">
            <Swatch color="var(--chart-1)" label="Nhập" />
            <Swatch color="var(--chart-2)" label="Xuất" />
            <Swatch color="var(--foreground)" label="Tồn cuối" line />
            <span className="text-muted-foreground">
              Nhập {qty(chartNumber(data.total_in))}, xuất {qty(chartNumber(data.total_out))}, tồn đầu{' '}
              {qty(chartNumber(data.opening_qty))}, tồn cuối {qty(closing)}
              {unit}. Bấm một cột để xem từng phiếu.
            </span>
          </div>
        </>
      )}
    </Card>
  )
}

function Swatch({ color, label, line = false }: { color: string; label: string; line?: boolean }) {
  return (
    <span className="flex items-center gap-1.5">
      <span aria-hidden className={line ? 'h-0.5 w-3 rounded-full' : 'size-2.5 rounded-sm'} style={{ backgroundColor: color }} />
      {label}
    </span>
  )
}

function FlowTooltip({ active, payload, unit }: { active?: boolean; payload?: { payload?: FlowRow }[]; unit: string }) {
  const row = active ? payload?.[0]?.payload : undefined
  if (!row) return null
  return (
    <div className="rounded-md border bg-popover px-3 py-2 text-xs shadow-md">
      <p className="font-semibold">
        {shortDate(row.point.start)} đến {shortDate(row.point.end)}
      </p>
      <p>Nhập {qty(row.in)}{unit}</p>
      <p>Xuất {qty(-row.out)}{unit}</p>
      <p>Tồn cuối {qty(row.end)}{unit}</p>
      <p className="text-muted-foreground">{row.point.doc_count} phiếu</p>
    </div>
  )
}
