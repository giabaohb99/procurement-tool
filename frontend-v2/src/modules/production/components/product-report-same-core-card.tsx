import { ChevronRight } from 'lucide-react'

import type { SameCoreRow } from '../types/product-report'
import { whereUsedPlace } from '../utils/bom-where-used-display'
import { formatCoreQty } from '../utils/product-report-core'
import { BomCardChip } from './bom-card-chip'

/** Một mã dùng ruột ở khổ điện thoại: mã ruột ở dòng đầu, rồi tên hàng, lượng ruột, quy cách thùng, nơi làm. Chạm thẻ mở bản định mức. */
export function ProductReportSameCoreCard({ row }: { row: SameCoreRow }) {
  return (
    <div className="space-y-1.5">
      <p className="text-xs text-muted-foreground">
        {row.has_core_code ? 'Ruột' : 'Cùng ruột với'} <span className="font-mono font-semibold text-foreground">{row.core_code}</span> {row.core_name}
      </p>
      <div className="flex items-center gap-1">
        <div className="min-w-0 flex-1">
          <p className="text-[15px] leading-snug font-semibold break-words">{row.name}</p>
          <p className="text-xs break-words text-muted-foreground"><span className="font-mono">{row.code}</span>{row.brand_name && ` · ${row.brand_name}`}</p>
        </div>
        <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
      </div>
      <div className="flex flex-wrap gap-1.5">
        {row.qty_per_unit !== null && <BomCardChip label="Ruột">{formatCoreQty(row)}</BomCardChip>}
        {row.carton_qty > 0 && <BomCardChip label="Thùng">{row.carton_qty.toLocaleString('vi-VN')} {row.base_unit_name}</BomCardChip>}
        <BomCardChip label="Nơi làm">{whereUsedPlace(row)}</BomCardChip>
      </div>
    </div>
  )
}
