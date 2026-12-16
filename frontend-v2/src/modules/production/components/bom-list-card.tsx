import { ChevronRight } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import { formatDate } from '@/shared/utils/format-date'
import type { BomSummary } from '../types/bom'
import { whereUsedPlace } from '../utils/bom-where-used-display'
import { BomStatusBadge } from './bom-status-badge'
import { CardField, CardFields } from './product-card-fields'

/**
 * Một bản định mức ở khổ điện thoại (duoc-CR-824, B05). Đầu thẻ: mã định mức mono + trạng thái; tên và mã sản phẩm;
 * lưới nơi sản xuất / phiên bản / số dòng / dòng chưa có mã; chân là mục đích, hiệu lực và ngày cập nhật. Ô trống bỏ hẳn. Bấm thẻ mở bản (do `DataTable` lo).
 */
export function BomListCard({ bom }: { bom: BomSummary }) {
  const validity = bom.valid_from ? `Hiệu lực ${formatDate(bom.valid_from)}${bom.valid_to ? ` đến ${formatDate(bom.valid_to)}` : ''}` : ''
  return (
    <div className="flex items-stretch gap-3">
      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex items-center gap-2">
          <span className="min-w-0 truncate font-mono text-[13px] font-semibold text-primary">{bom.code}</span>
          <span className="ml-auto flex shrink-0 items-center gap-1.5">
            {bom.is_default && <Badge variant="secondary" className="text-[11px]">Mặc định</Badge>}
            <BomStatusBadge status={bom.status} label={bom.status_label} />
          </span>
        </div>
        <div>
          <p className="line-clamp-2 break-words text-[15px] font-semibold leading-snug">{bom.product_name}</p>
          <p className="font-mono text-xs text-muted-foreground">{bom.product_code}</p>
        </div>
        <CardFields className="rounded-md bg-muted/40 px-2.5 py-2">
          <CardField label="Làm tại" wide>{whereUsedPlace(bom)}</CardField>
          <CardField label="Phiên bản" numeric>{bom.version_no}</CardField>
          <CardField label="Số dòng" numeric>{bom.line_count}</CardField>
          <CardField label="Dòng chưa có mã" numeric className={bom.unnamed_line_count > 0 ? 'text-amber-700 dark:text-amber-400' : undefined}>
            {bom.unnamed_line_count > 0 ? bom.unnamed_line_count : ''}
          </CardField>
        </CardFields>
        <p className="flex flex-wrap items-center gap-x-2 gap-y-0.5 border-t pt-2 text-[11px] leading-snug text-muted-foreground">
          <span>{bom.purpose_label}</span>
          {validity && <span>{validity}</span>}
          {bom.updated_at && <span className="ml-auto tabular-nums">Cập nhật {formatDate(bom.updated_at)}</span>}
        </p>
      </div>
      <ChevronRight className="size-4 shrink-0 self-center text-muted-foreground" aria-hidden />
    </div>
  )
}
