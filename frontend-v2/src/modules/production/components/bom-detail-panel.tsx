import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { useBom } from '../hooks/use-boms'
import { useBomLabelCheck } from '../hooks/use-bom-label-check'
import type { BomExportScope } from '../hooks/use-bom-lifecycle-handlers'
import { hasFormulaLines, useFormulaViewTiming } from '../hooks/use-formula-view-timing'
import type { BomDetail } from '../types/bom'
import { buildBomLabelNotes, buildLabelFixRows } from '../utils/bom-label-notes'
import { BomActionBar } from './bom-action-bar'
import { BomFactGrid } from './bom-fact-grid'
import { BomContentHiddenNotice } from './bom-content-hidden-notice'
import { BomNote } from './bom-note'
import { BomSectionNav, type BomSection } from './bom-section-nav'
import { BomLinesTable } from './bom-lines-table'
import { BomDefaultBadge } from './bom-default-badge'
import { BomStatusBadge } from './bom-status-badge'
import { BomValidityBadge } from './bom-validity-badge'
import { BomViewStatsPanel } from './bom-view-stats-panel'
import { BomWarningList } from './bom-warning-list'
import { FormulaViewNotice } from './formula-view-notice'
import { MaterialNeedPanel } from './material-need-panel'
import { ProductHistoryTimeline } from './product-history-timeline'
import { ProductTabMessage } from './product-tab-section'

interface BomDetailPanelProps {
  bomId: number
  /** Nút Sửa bật chế độ sửa tại chỗ của trang bản. */
  onEdit?: () => void
  /** Trang giữ việc đo thời lượng (để vào / ra chế độ sửa không mở phiên thứ hai) và truyền cờ *đang đo* xuống; khi có thì panel KHÔNG tự đo. */
  externalTiming?: boolean
}

function Body({ bom, onEdit, externalTiming }: { bom: BomDetail; onEdit?: () => void; externalTiming?: boolean }) {
  const { can } = usePermission()
  // Đo thời lượng xem công thức (duoc-CR-818): theo bom.id, nên tải lại bản sau khi sửa dòng không mở phiên thứ hai.
  const ownTiming = useFormulaViewTiming(bom.id, externalTiming === undefined && hasFormulaLines(bom.lines))
  const timing = externalTiming ?? ownTiming
  // Số lượng và mức chi tiết đang xem ở *Tính vật tư*, để *Xuất Excel* ra đúng lượng đó.
  const [exportScope, setExportScope] = useState<BomExportScope | null>(null)
  const warnedLineNos = useMemo(
    () => new Set(bom.warnings.flatMap((w) => (typeof w.line_no === 'number' ? [w.line_no] : []))),
    [bom.warnings],
  )
  const output = useMemo(() => ({ baseQty: bom.base_qty, baseUnitName: bom.base_unit_name }), [bom.base_qty, bom.base_unit_name])
  //  Bản hết hiệu lực không sửa được nữa nên không đối chiếu nhãn.
  const { data: labelCheck } = useBomLabelCheck(bom.product_id, can('bom', 'read') && bom.status !== BOM_STATUS_CODE.RETIRED)
  const labelNotes = useMemo(() => buildBomLabelNotes(bom.status === BOM_STATUS_CODE.RETIRED ? undefined : labelCheck, bom, bom.lines, (l) => String(l.id)), [labelCheck, bom])
  const warningItems = bom.warnings.map((w, i) => ({
    key: `${w.code}-${i}`,
    text: w.line_no ? `Dòng ${w.line_no}: ${w.message}` : w.message,
  }))

  //  Thanh phân đoạn dính (duoc-CR-839): chỉ trang bản, chỉ các phần có thật (dòng, tính vật tư khi có dòng; Ai đã xem khi có `bom.approve`).
  const hasLines = bom.lines.length > 0
  const canSeeViews = can('bom', 'approve')
  const sections: BomSection[] = [
    { id: 'bom-sec-info', label: 'Thông tin' },
    ...(hasLines ? [{ id: 'bom-sec-lines', label: 'Dòng thành phần' }, { id: 'bom-sec-explode', label: 'Tính vật tư' }] : []),
    ...(canSeeViews ? [{ id: 'bom-sec-views', label: 'Ai đã xem' }] : []),
    { id: 'bom-sec-history', label: 'Lịch sử' },
  ]

  return (
    <div className="space-y-3">
      <BomSectionNav sections={sections} />
      <section className="space-y-4 rounded-lg border bg-card p-3 max-md:space-y-3 sm:p-4">
        {/* Phần Thông tin (đầu phiếu, nút, cảnh báo) là một khối riêng, tách khỏi Dòng thành phần để thanh phân đoạn tô đúng phần đang xem. */}
        <div id="bom-sec-info" className="space-y-4 max-md:space-y-3">
          <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-3 max-md:items-center max-md:gap-y-2">
            {/*  Trang bản ở điện thoại (duoc-CR-838): tiêu đề trang đã in mã bản nên thẻ bỏ mã, chỉ còn số bản + huy hiệu. Điện thoại: mã bản cỡ vừa CÙNG DÒNG với số bản + huy hiệu (`contents` cho ba thứ thành con trực tiếp của hàng). */}
            <div className="min-w-0 space-y-1 max-md:flex max-md:flex-wrap max-md:items-center max-md:gap-x-2 max-md:gap-y-1 max-md:space-y-0">
              <h3 className="break-all text-base font-semibold leading-tight max-md:hidden">{bom.code}</h3>
              <div className="flex flex-wrap items-center gap-2 text-sm max-md:contents max-md:text-xs">
                <span className="text-muted-foreground">Bản {bom.version_no}</span>
                <BomStatusBadge status={bom.status} label={bom.status_label} />
                <BomValidityBadge bom={bom} />
                {bom.is_default && <BomDefaultBadge />}
              </div>
            </div>
            <BomActionBar bom={bom} onEdit={onEdit} exportScope={exportScope} labelFix={buildLabelFixRows(labelCheck, bom.id)} />
          </div>
          <BomFactGrid bom={bom} />
          <BomNote text={bom.note} />
          <BomWarningList title="Cảnh báo" items={warningItems} />
          <BomContentHiddenNotice bom={bom} />
          {timing && <FormulaViewNotice />}
        </div>
        <div id="bom-sec-lines">
          <BomLinesTable bom={bom} output={output} warnedLineNos={warnedLineNos} labelNotes={labelNotes} />
        </div>
      </section>

      {/* Hao hụt và vật tư phải cấp theo số lượng, mở ra là có kết quả (duoc-CR-920, 924). */}
      {hasLines && (
        <div id="bom-sec-explode">
          <MaterialNeedPanel key={bom.id} bom={bom} onScopeChange={setExportScope} />
        </div>
      )}

      {/* Công cụ phụ của bản gom một thẻ, ngăn bằng vạch: ai đã xem, lịch sử. */}
      <div className="divide-y overflow-hidden rounded-lg border bg-card">
        {canSeeViews && (
          <div id="bom-sec-views">
            <BomViewStatsPanel bomId={bom.id} className="rounded-none border-0" />
          </div>
        )}
        <div id="bom-sec-history">
          <ProductHistoryTimeline object="bom" id={bom.id} collapsible className="rounded-none border-0" />
        </div>
      </div>
    </div>
  )
}

/**
 * Khối chi tiết một bản định mức: đầu phiếu, cảnh báo, dòng, nút vòng đời, bung lượng thử, lịch sử của bản.
 * Mở bản là đúng MỘT lượt `GET /api/boms/{id}`; không gọi bung, in, xuất.
 */
export function BomDetailPanel({ bomId, onEdit, externalTiming }: BomDetailPanelProps) {
  const { can } = usePermission()
  const { data, isLoading, isError, refetch } = useBom(bomId, { enabled: can('bom', 'read') })

  if (isLoading) return <ProductTabMessage>Đang tải bản định mức…</ProductTabMessage>
  if (isError || !data) {
    return (
      <ProductTabMessage tone="error">
        Không tải được bản định mức.{' '}
        <Button type="button" variant="link" size="sm" onClick={() => void refetch()}>
          Thử lại
        </Button>
      </ProductTabMessage>
    )
  }
  return <Body key={data.id} bom={data} onEdit={onEdit} externalTiming={externalTiming} />
}
