import { ArrowUpToLine } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import type { BomWhereUsedItem } from '../types/bom-where-used'
import { whereUsedBasis, whereUsedPlace, whereUsedSupplier } from '../utils/bom-where-used-display'
import { formatDecimal } from '../utils/decimal-format'
import { BomStatusBadge } from './bom-status-badge'
import { CardField, CardFields } from './product-card-fields'

interface BomWhereUsedCardProps {
  row: BomWhereUsedItem
  canPush: boolean
  onPush: () => void
}

/**
 * Một dòng *Dùng ở đâu* ở khổ điện thoại (duoc-CR-824): đầu thẻ là mã sản phẩm dùng nó và trạng thái bản, dưới là tên, rồi lưới
 * lượng / đơn vị / vai / bên cấp vật tư; chân thẻ có mã định mức, nơi sản xuất và nút *Tra tiếp*. Mã định mức ở chân thẻ là liên kết mở bản; thẻ không bấm cả khối vì có nút *Tra tiếp* bên trong.
 */
export function BomWhereUsedCard({ row, canPush, onPush }: BomWhereUsedCardProps) {
  const qty = formatDecimal(row.qty)
  return (
    <div className="space-y-2.5 text-sm">
      <div className="flex items-center justify-between gap-2">
        <span className="min-w-0 truncate font-mono text-[13px] font-semibold text-primary">{row.product_code}</span>
        <span className="flex shrink-0 items-center gap-1.5">
          {row.is_default && <Badge variant="secondary" className="text-[11px]">Mặc định</Badge>}
          <BomStatusBadge status={row.status} label={row.status_label} />
        </span>
      </div>
      <p className="line-clamp-2 break-words text-[15px] font-semibold leading-snug">{row.product_name}</p>
      <CardFields className="rounded-md bg-muted/40 p-2.5">
        <CardField label="Lượng" numeric>{qty ? `${qty}${row.unit_name ? ` ${row.unit_name}` : ''}` : ''}</CardField>
        <CardField label="Vai trong định mức">{row.line_role_label}</CardField>
        <CardField label="Tính lượng theo" wide>{whereUsedBasis(row)}</CardField>
        <CardField label="Bên cấp vật tư">{whereUsedSupplier(row)}</CardField>
        <CardField label="Nơi sản xuất">{whereUsedPlace(row)}</CardField>
      </CardFields>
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
