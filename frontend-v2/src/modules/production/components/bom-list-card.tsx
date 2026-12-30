import { ChevronRight, MapPin, TriangleAlert } from 'lucide-react'

import type { ReactNode } from 'react'

import { formatDate } from '@/shared/utils/format-date'
import type { BomSummary } from '../types/bom'
import { whereUsedPlace } from '../utils/bom-where-used-display'
import { BomCardChip } from './bom-card-chip'
import { BomDefaultBadge } from './bom-default-badge'
import { BomLabelNote } from './bom-label-note'
import { BomStatusBadge } from './bom-status-badge'
import { BomValidityBadge } from './bom-validity-badge'

/**
 * Một bản định mức ở khổ điện thoại (duoc-CR-838, làm lại gọn). Dòng 1: mã bản (mono đậm) cùng huy hiệu Mặc định (nếu có) và trạng thái;
 * dòng 2 tên sản phẩm; dòng 3 mã sản phẩm; hàng chip: mục đích, làm tại, phiên bản, số dòng, và chip amber khi còn dòng chưa có mã
 * (chỉ hiện khi lớn hơn 0); ngày cập nhật nằm cạnh mã sản phẩm, mũi tên mở bên phải tên. Không khung lồng. Bấm thẻ mở bản (do `DataTable` lo).
 * `hideProduct`: trong trang mã thì tên và mã sản phẩm đã ở đầu trang, chỉ còn ngày cập nhật (duoc-CR-897). `action`: nút của thẻ, thế chỗ mũi tên mở.
 */
export function BomListCard({ bom, hideProduct = false, action, labelProblem }: { bom: BomSummary; hideProduct?: boolean; action?: ReactNode; labelProblem?: string | null }) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center gap-2">
        <span className="min-w-0 break-all font-mono text-[13px] font-bold text-primary">{bom.code}</span>
        <span className="ml-auto flex shrink-0 items-center gap-1.5">
          {bom.is_default && <BomDefaultBadge />}
          <BomStatusBadge status={bom.status} label={bom.status_label} />
          <BomValidityBadge bom={bom} />
        </span>
      </div>
      <div className="flex items-center gap-1">
        <div className="min-w-0 flex-1">
          {!hideProduct && <p className="line-clamp-2 break-words text-[15px] font-semibold leading-snug">{bom.product_name}</p>}
          <p className="flex items-baseline justify-between gap-2 text-xs text-muted-foreground">
            {!hideProduct && <span className="min-w-0 break-all font-mono">{bom.product_code}</span>}
            <span className="shrink-0 tabular-nums">{bom.updated_at ? `Cập nhật ${formatDate(bom.updated_at)}` : ''}</span>
          </p>
        </div>
        {action ?? <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />}
      </div>
      <div className="flex flex-wrap items-center gap-1.5">
        <BomCardChip>{bom.purpose_label}</BomCardChip>
        <BomCardChip icon={MapPin}>{whereUsedPlace(bom)}</BomCardChip>
        <BomCardChip>Bản {bom.version_no}</BomCardChip>
        <BomCardChip>{bom.line_count} dòng</BomCardChip>
        {bom.unnamed_line_count > 0 && <BomCardChip icon={TriangleAlert} tone="warn">{bom.unnamed_line_count} dòng chưa có mã</BomCardChip>}
      </div>
      {labelProblem && <BomLabelNote text={labelProblem} />}
    </div>
  )
}
