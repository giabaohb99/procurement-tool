import { QrCode } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { buildLabelUrl } from '../utils/product-label'

/** Nút *In tem* ở trang mã (duoc-CR-889): mở trang in ở thẻ mới, chọn QR hoặc mã vạch, khổ tem và số tem ở đó. */
export function ProductLabelButton({ productId }: { productId: number }) {
  return (
    <Button type="button" variant="outline" asChild>
      <Link to={buildLabelUrl([productId])} target="_blank" rel="noreferrer"><QrCode aria-hidden />In tem</Link>
    </Button>
  )
}
