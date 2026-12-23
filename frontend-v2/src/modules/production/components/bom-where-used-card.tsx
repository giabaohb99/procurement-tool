import { ArrowUpToLine, MapPin } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import type { BomWhereUsedItem } from '../types/bom-where-used'
import { whereUsedBasis, whereUsedPlace, whereUsedSupplier } from '../utils/bom-where-used-display'
import { formatDecimal } from '../utils/decimal-format'
import { BomDefaultBadge } from './bom-default-badge'
import { BomStatusBadge } from './bom-status-badge'
import { BomCardChip } from './bom-card-chip'

interface BomWhereUsedCardProps {
  row: BomWhereUsedItem
  canPush: boolean
  onPush: () => void
}

/**
 * Một dòng *Dùng trong sản phẩm* ở khổ điện thoại (duoc-CR-824): đầu thẻ là mã sản phẩm dùng nó và trạng thái bản, dưới là tên, rồi hàng chip
 * lượng / vai / cách tính / bên cấp vật tư / nơi làm; chân thẻ có mã định mức, nơi sản xuất và nút *Tra tiếp*. Mã định mức ở chân thẻ là liên kết mở bản; thẻ không bấm cả khối vì có nút *Tra tiếp* bên trong.
 */
export function BomWhereUsedCard({ row, canPush, onPush }: BomWhereUsedCardProps) {
  const qty = formatDecimal(row.qty)
  return (
    <div className="space-y-2.5 text-sm">
      <div className="flex items-center justify-between gap-2">
        <span className="min-w-0 truncate font-mono text-[13px] font-semibold text-primary">{row.product_code}</span>
        <span className="flex shrink-0 items-center gap-1.5">
          {row.is_default && <BomDefaultBadge />}
          <BomStatusBadge status={row.status} label={row.status_label} />
        </span>
      </div>
      <p className="line-clamp-2 break-words text-[15px] font-semibold leading-snug">{row.product_name}</p>
      <div className="flex flex-wrap gap-1.5">
        {qty && <BomCardChip label="Lượng cần">{`${qty}${row.unit_name ? ` ${row.unit_name}` : ''}`}</BomCardChip>}
        {row.line_role_label && <BomCardChip>{row.line_role_label}</BomCardChip>}
        <BomCardChip>{whereUsedBasis(row)}</BomCardChip>
        {whereUsedSupplier(row) && <BomCardChip label="Bên cấp">{whereUsedSupplier(row)}</BomCardChip>}
        <BomCardChip icon={MapPin}>{whereUsedPlace(row)}</BomCardChip>
      </div>
      <div className="flex items-center justify-between gap-2 border-t pt-2 text-[11px] text-muted-foreground">
        <Link to={appRoutes.production.bomDetail(row.bom_id)} className="min-w-0 truncate font-mono text-[13px] text-primary underline-offset-2 hover:underline">
          {row.bom_code} · bản {row.version_no}
        </Link>
        <Button
          type="button" size="sm" variant="outline" className="h-8 shrink-0 gap-1 px-2.5 text-[13px]"
          disabled={!canPush} onClick={onPush}
        >
          <ArrowUpToLine className="size-3.5" aria-hidden /> Tra tiếp
        </Button>
      </div>
    </div>
  )
}
