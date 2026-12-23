import { ArrowUpToLine } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { BomStatusBadge } from '../components/bom-status-badge'
import type { BomWhereUsedItem } from '../types/bom-where-used'
import { formatDecimal } from '../utils/decimal-format'
import { whereUsedBasis, whereUsedPlace, whereUsedSupplier } from '../utils/bom-where-used-display'

interface ColumnOptions {
  /** Có thể tra tiếp lên mã này không (chưa nằm trong đường tra, chưa chạm trần). */
  canPush: (productId: number) => boolean
  onPush: (row: BomWhereUsedItem) => void
}

/**
 * Cột bảng *Dùng trong sản phẩm*. Bốn cột ít dùng (phiên bản, bản mặc định, tính lượng theo, bên cấp vật tư) ẩn sẵn, bật ở nút *Cột*; bản mặc định đã có ô lọc. Không cột nào xếp được: máy chủ luôn xếp theo mã sản phẩm rồi mã bản (luật xếp cột mục 8, cấm
 * bật xếp ở cột mà máy chủ không nhận khóa).
 */
export function buildWhereUsedColumns({ canPush, onPush }: ColumnOptions): DataTableColumn<BomWhereUsedItem>[] {
  return [
    {
      key: 'product_code', header: 'Mã sản phẩm', width: 130, hideable: false,
      cell: (r) => (
        <Link to={appRoutes.production.productDetail(r.product_id)} className="font-mono text-primary hover:underline">{r.product_code}</Link>
      ),
    },
    { key: 'product_name', header: 'Tên sản phẩm', width: 200, wrap: true, cell: (r) => r.product_name },
    {
      key: 'bom_code', header: 'Mã định mức', width: 175,
      cell: (r) => <Link to={appRoutes.production.bomDetail(r.bom_id)} className="font-mono text-primary hover:underline">{r.bom_code}</Link>,
    },
    { key: 'version_no', header: 'Phiên bản', width: 110, align: 'right', defaultHidden: true, cell: (r) => r.version_no },
    { key: 'status', header: 'Trạng thái', width: 115, cell: (r) => <BomStatusBadge status={r.status} label={r.status_label} /> },
    { key: 'is_default', header: 'Bản mặc định', width: 130, defaultHidden: true, cell: (r) => (r.is_default ? <Badge variant="secondary">Mặc định</Badge> : '') },
    { key: 'line_role', header: 'Vai trong định mức', width: 170, wrap: true, cell: (r) => r.line_role_label },
    { key: 'qty', header: 'Lượng cần', width: 100, align: 'right', cell: (r) => formatDecimal(r.qty) ?? <span className="text-muted-foreground">—</span> },
    { key: 'unit_name', header: 'Đơn vị', width: 85, cell: (r) => r.unit_name ?? '' },
    { key: 'qty_basis', header: 'Tính lượng theo', width: 160, defaultHidden: true, cell: whereUsedBasis },
    { key: 'supplied_by', header: 'Bên cấp vật tư', width: 135, defaultHidden: true, cell: whereUsedSupplier },
    { key: 'place', header: 'Làm tại', width: 150, wrap: true, cell: whereUsedPlace },
    {
      key: 'push', header: 'Tra tiếp', width: 110, hideable: false, stickyRight: true,
      cell: (r) => (
        <Button
          type="button" size="sm" variant="outline" className="h-7 gap-1 px-2 text-xs"
          disabled={!canPush(r.product_id)}
          title={`Tra xem mã ${r.product_code} lại nằm trong những định mức nào`}
          onClick={() => onPush(r)}
        >
          <ArrowUpToLine className="size-3.5" aria-hidden /> Tra tiếp
        </Button>
      ),
    },
  ]
}
