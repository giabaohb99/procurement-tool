import { Copy } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'

/** Nút *Nhân bản* ở trang mã (duoc-CR-887): mở trang Thêm đã điền sẵn. Đang sửa dở thì khóa, kẻo rời trang là mất phần chưa lưu. */
export function ProductCopyButton({ productId, formDirty }: { productId: number; formDirty: boolean }) {
  const { can } = usePermission()
  if (!can('product', 'create')) return null
  const label = <><Copy />Nhân bản</>
  if (formDirty) return <Button type="button" variant="outline" disabled title="Lưu thay đổi trước rồi nhân bản">{label}</Button>
  return <Button type="button" variant="outline" asChild><Link to={appRoutes.production.productCopy(productId)}>{label}</Link></Button>
}
