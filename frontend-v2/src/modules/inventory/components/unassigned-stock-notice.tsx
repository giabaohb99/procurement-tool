import { Link } from 'react-router-dom'

import { Card } from '@/shared/ui/card'
import { formatQuantity } from '@/shared/utils/format-money'
import { useUnassignedFinished } from '../hooks/use-finished-stock'
import { buildAssignLotHref } from '../utils/finished-stock-rules'

const MAX_SHOWN = 5

/** Nhắc phần thành phẩm đang có trong sổ mà chưa khai số lô — chưa biết HSD nên không kiểm soát được hàng hết hạn. */
export function UnassignedStockNotice({ canCreate }: { canCreate: boolean }) {
  const { data } = useUnassignedFinished()
  if (!data?.length) return null
  return (
    <Card className="mb-4 gap-1.5 border-warning/50 bg-warning/5 p-4 text-sm">
      <span className="font-medium">{data.length} chỗ hàng chưa khai số lô, hạn sử dụng</span>
      <ul className="space-y-0.5 text-muted-foreground">
        {data.slice(0, MAX_SHOWN).map((r) => (
          <li key={`${r.company_id}-${r.product_code}-${r.warehouse_code}`}>
            <span className="font-medium text-foreground">{r.product_code}</span> · kho {r.warehouse_code} · {formatQuantity(r.qty)}
            {canCreate && (
              <>
                {' · '}
                <Link className="text-primary underline-offset-2 hover:underline" to={buildAssignLotHref(r)}>
                  Khai lô
                </Link>
              </>
            )}
          </li>
        ))}
        {data.length > MAX_SHOWN && <li>và {data.length - MAX_SHOWN} chỗ khác, xem cột Chưa khai lô ở cách xem Theo mã hàng</li>}
      </ul>
    </Card>
  )
}
