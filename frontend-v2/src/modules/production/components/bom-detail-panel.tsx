import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import { useBomCost } from '../hooks/use-bom-cost'
import { useBom } from '../hooks/use-boms'
import type { BomExportScope } from '../hooks/use-bom-lifecycle-handlers'
import { hasFormulaLines, useFormulaViewTiming } from '../hooks/use-formula-view-timing'
import type { BomDetail } from '../types/bom'
import { BomActionBar } from './bom-action-bar'
import { BomFactGrid } from './bom-fact-grid'
import { BomNote } from './bom-note'
import { BomSectionNav, type BomSection } from './bom-section-nav'
import { BomExplodePanel } from './bom-explode-panel'
import { BomLinesTable } from './bom-lines-table'
import { BomCostPanel } from './bom-cost-panel'
import { BomDefaultBadge } from './bom-default-badge'
import { BomStatusBadge } from './bom-status-badge'
import { BomViewStatsPanel } from './bom-view-stats-panel'
import { BomWarningList } from './bom-warning-list'
import { FormulaViewNotice } from './formula-view-notice'
import { ProductHistoryTimeline } from './product-history-timeline'
import { ProductTabMessage } from './product-tab-section'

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
  const inTab = mode === 'tab'
  // Đo thời lượng xem công thức (duoc-CR-818): theo bom.id, nên tải lại bản sau khi sửa dòng không mở phiên thứ hai.
  const ownTiming = useFormulaViewTiming(bom.id, externalTiming === undefined && hasFormulaLines(bom.lines))
  const timing = externalTiming ?? ownTiming
  // Kết quả bung gần nhất, để *Xuất Excel* xuất đúng số vừa bung (chỉ khi bung mọi tầng).
  const [exportScope, setExportScope] = useState<BomExportScope | null>(null)
  const warnedLineNos = useMemo(
    () => new Set(bom.warnings.flatMap((w) => (typeof w.line_no === 'number' ? [w.line_no] : []))),
    [bom.warnings],
  )
  const output = useMemo(() => ({ baseQty: bom.base_qty, baseUnitName: bom.base_unit_name }), [bom.base_qty, bom.base_unit_name])
  const warningItems = bom.warnings.map((w, i) => ({
    key: `${w.code}-${i}`,
    text: w.line_no ? `Dòng ${w.line_no}: ${w.message}` : w.message,
  }))

  //  Thanh phân đoạn dính (duoc-CR-839): chỉ trang bản, chỉ các phần có thật (dòng, tính vật tư khi có dòng; Ai đã xem khi có `bom.approve`).
  const hasLines = bom.lines.length > 0
  const canSeeViews = can('bom', 'approve')
  const canSeeCost = hasLines && can('bom_cost', 'read')
  // Giá thành (duoc-CR-876): không có `bom_cost.read` thì không gọi API; tiền từng dòng vào thẳng bảng, phần cộng nằm ngay dưới.
  const cost = useBomCost(bom.id, { enabled: canSeeCost })
  const sections: BomSection[] = [
    { id: 'bom-sec-info', label: 'Thông tin' },
    ...(hasLines ? [{ id: 'bom-sec-lines', label: 'Dòng thành phần' }] : []),
    ...(canSeeCost ? [{ id: 'bom-sec-cost', label: 'Giá thành' }] : []),
    ...(hasLines ? [{ id: 'bom-sec-explode', label: 'Tính vật tư' }] : []),
    ...(canSeeViews ? [{ id: 'bom-sec-views', label: 'Ai đã xem' }] : []),
    { id: 'bom-sec-history', label: 'Lịch sử' },
  ]

  return (
    <div className={cn(inTab ? 'space-y-4' : 'space-y-3')}>
      {!inTab && <BomSectionNav sections={sections} />}
      {/* Trong tab của mã, khung ngoài là thẻ của tab (ProductTabSection) nên bản KHÔNG vẽ thêm khung riêng: chỉ ngăn bằng vạch. */}
      <section className={cn('space-y-4 max-md:space-y-3', inTab ? 'border-t pt-4 max-md:pt-3' : 'rounded-lg border bg-card p-3 sm:p-4')}>
        {/* Phần Thông tin (đầu phiếu, nút, cảnh báo) là một khối riêng, tách khỏi Dòng thành phần để thanh phân đoạn tô đúng phần đang xem. */}
        <div id={inTab ? undefined : 'bom-sec-info'} className="space-y-4 max-md:space-y-3">
          <div className={cn('flex flex-wrap items-start justify-between gap-x-4 gap-y-3 max-md:gap-y-2', !inTab && 'max-md:items-center')}>
            {/*  Trang bản ở điện thoại (duoc-CR-838): tiêu đề trang đã in mã bản nên thẻ bỏ mã, chỉ còn số bản + huy hiệu. Điện thoại: mã bản cỡ vừa CÙNG DÒNG với số bản + huy hiệu (`contents` cho ba thứ thành con trực tiếp của hàng). */}
            <div className="min-w-0 space-y-1 max-md:flex max-md:flex-wrap max-md:items-center max-md:gap-x-2 max-md:gap-y-1 max-md:space-y-0">
              <h3 className={cn('break-all text-base font-semibold leading-tight max-md:text-[15px]', !inTab && 'max-md:hidden')}>{bom.code}</h3>
              <div className="flex flex-wrap items-center gap-2 text-sm max-md:contents max-md:text-xs">
                <span className="text-muted-foreground">Bản {bom.version_no}</span>
                <BomStatusBadge status={bom.status} label={bom.status_label} />
                {bom.is_default && <BomDefaultBadge />}
              </div>
            </div>
            <BomActionBar bom={bom} mode={mode} onEdit={onEdit} exportScope={exportScope} />
          </div>
          <BomFactGrid bom={bom} />
          <BomNote text={bom.note} />
          <BomWarningList title="Cảnh báo" items={warningItems} />
          {timing && <FormulaViewNotice />}
        </div>
        <div id={inTab ? undefined : 'bom-sec-lines'}>
          <BomLinesTable lines={bom.lines} output={output} warnedLineNos={warnedLineNos} cost={canSeeCost ? cost.data : undefined} />
        </div>
        {canSeeCost && (
          <div id={inTab ? undefined : 'bom-sec-cost'}>
            <BomCostPanel cost={cost.data} error={cost.error} onRetry={() => void cost.refetch()} canEditFees={can('bom_cost', 'write') && bom.status !== BOM_STATUS_CODE.RETIRED} />
          </div>
        )}
      </section>

      {/* Công cụ phụ của bản gom một thẻ, ngăn bằng vạch: bung thử, ai đã xem, lịch sử. */}
      <div className={cn('divide-y overflow-hidden', inTab ? 'border-t' : 'rounded-lg border bg-card')}>
        <div id={inTab ? undefined : 'bom-sec-explode'}>
          <BomExplodePanel key={bom.id} bom={bom} onScopeChange={setExportScope} className="rounded-none border-0" />
        </div>
        {canSeeViews && (
          <div id={inTab ? undefined : 'bom-sec-views'}>
            <BomViewStatsPanel bomId={bom.id} className="rounded-none border-0" />
          </div>
        )}
        <div id={inTab ? undefined : 'bom-sec-history'}>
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
export function BomDetailPanel({ bomId, mode = 'tab', onEdit, externalTiming }: BomDetailPanelProps) {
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
  return <Body key={data.id} bom={data} mode={mode} onEdit={onEdit} externalTiming={externalTiming} />
}
