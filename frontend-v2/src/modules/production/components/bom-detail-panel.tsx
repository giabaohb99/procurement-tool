import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { useBom } from '../hooks/use-boms'
import { hasFormulaLines, useFormulaViewTiming } from '../hooks/use-formula-view-timing'
import type { BomDetail } from '../types/bom'
import { BomDecimalCell } from './bom-decimal-cell'
import { BomEditActions } from './bom-edit-actions'
import { BomExplodePanel } from './bom-explode-panel'
import { BomLifecycleActions, type BomExportScope } from './bom-lifecycle-actions'
import { BomLinesTable } from './bom-lines-table'
import { BomStatusBadge } from './bom-status-badge'
import { BomViewStatsPanel } from './bom-view-stats-panel'
import { BomWarningList } from './bom-warning-list'
import { FormulaViewNotice } from './formula-view-notice'
import { ProductHistoryTimeline } from './product-history-timeline'

function Fact({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <span className="whitespace-nowrap">
      <span className="text-muted-foreground">{label}: </span>
      {children}
    </span>
  )
}

interface BomDetailPanelProps {
  bomId: number
  /** `tab`: trong tab Định mức của mã; `page`: trang bản (nút Sửa bật chế độ sửa tại chỗ qua `onEdit`). */
  mode?: 'tab' | 'page'
  onEdit?: () => void
  /** Trang giữ việc đo thời lượng (để vào / ra chế độ sửa không mở phiên thứ hai) và truyền cờ *đang đo* xuống; khi có thì panel KHÔNG tự đo. */
  externalTiming?: boolean
}

function Body({ bom, mode, onEdit, externalTiming }: { bom: BomDetail; mode: 'tab' | 'page'; onEdit?: () => void; externalTiming?: boolean }) {
  const { can } = usePermission()
  // Đo thời lượng xem công thức (duoc-CR-818): theo bom.id, nên tải lại bản sau khi sửa dòng không mở phiên thứ hai.
  const ownTiming = useFormulaViewTiming(bom.id, externalTiming === undefined && hasFormulaLines(bom.lines))
  const timing = externalTiming ?? ownTiming
  // Kết quả bung gần nhất, để *Xuất Excel* xuất đúng số vừa bung (chỉ khi bung mọi tầng).
  const [exportScope, setExportScope] = useState<BomExportScope | null>(null)
  const warnedLineNos = useMemo(
    () => new Set(bom.warnings.flatMap((w) => (typeof w.line_no === 'number' ? [w.line_no] : []))),
    [bom.warnings],
  )
  const warningItems = bom.warnings.map((w, i) => ({
    key: `${w.code}-${i}`,
    text: w.line_no ? `Dòng ${w.line_no}: ${w.message}` : w.message,
  }))

  return (
    <div className="space-y-4">
      <section className="space-y-3 rounded-lg border bg-card p-3 sm:p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="flex flex-wrap items-center gap-2 text-sm font-semibold">
            {bom.code} · bản {bom.version_no}
            <BomStatusBadge status={bom.status} label={bom.status_label} />
            {bom.is_default && <span className="rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">Mặc định</span>}
          </h3>
          <div className="flex flex-wrap items-center gap-2">
            <BomEditActions bom={bom} mode={mode} onEdit={onEdit} />
            <BomLifecycleActions bom={bom} exportScope={exportScope} />
          </div>
        </div>
        <div className="flex flex-wrap gap-x-5 gap-y-1 text-sm">
          <Fact label="Nơi làm">{bom.processor_name || 'Dùng chung'}</Fact>
          <Fact label="Mục đích">{bom.purpose_label}{bom.company_name ? ` (${bom.company_name})` : ''}</Fact>
          <Fact label="Thùng"><BomDecimalCell value={bom.carton_qty} /></Fact>
          <Fact label="Hộp"><BomDecimalCell value={bom.box_qty} /></Fact>
          <Fact label="Đơn vị gốc"><BomDecimalCell value={bom.base_qty} suffix={bom.base_unit_name} /></Fact>
          <Fact label="Tỷ trọng"><BomDecimalCell value={bom.density} /></Fact>
          {bom.valid_from && <Fact label="Từ ngày">{formatDate(bom.valid_from)}</Fact>}
          {bom.valid_to && <Fact label="Đến ngày">{formatDate(bom.valid_to)}</Fact>}
          {bom.replaces_bom_id && (
            <Fact label="Thay cho">
              <Link to={appRoutes.production.bomDetail(bom.replaces_bom_id)} className="text-primary hover:underline">
                bản trước
              </Link>
            </Fact>
          )}
          {bom.updated_by_name && (
            <Fact label="Sửa lần cuối">
              {bom.updated_by_name}, {formatDateTime(bom.updated_at)}
            </Fact>
          )}
        </div>
        {bom.note && <p className="whitespace-pre-line break-words text-sm text-muted-foreground">{bom.note}</p>}
        <BomWarningList title="Cảnh báo" items={warningItems} />
        {timing && <FormulaViewNotice />}
        <BomLinesTable lines={bom.lines} warnedLineNos={warnedLineNos} />
      </section>

      <BomExplodePanel key={bom.id} bom={bom} onScopeChange={setExportScope} />

      {can('bom', 'approve') && <BomViewStatsPanel bomId={bom.id} />}

      <ProductHistoryTimeline object="bom" id={bom.id} collapsible />
    </div>
  )
}

/**
 * Khối chi tiết một bản định mức: đầu phiếu, cảnh báo, dòng, nút vòng đời, bung lượng thử, lịch sử của bản.
 * Mở bản là đúng MỘT lượt `GET /api/boms/{id}`; không gọi bung, in, xuất.
 */
export function BomDetailPanel({ bomId, mode = 'tab', onEdit, externalTiming }: BomDetailPanelProps) {
  const { can } = usePermission()
  const { data, isLoading, isError, refetch } = useBom(bomId, { enabled: can('bom', 'read') })

  if (isLoading) return <p className="py-6 text-center text-sm text-muted-foreground">Đang tải bản định mức…</p>
  if (isError || !data) {
    return (
      <div className="py-6 text-center text-sm text-destructive">
        Không tải được bản định mức.{' '}
        <Button type="button" variant="link" size="sm" onClick={() => void refetch()}>
          Thử lại
        </Button>
      </div>
    )
  }
  return <Body key={data.id} bom={data} mode={mode} onEdit={onEdit} externalTiming={externalTiming} />
}
