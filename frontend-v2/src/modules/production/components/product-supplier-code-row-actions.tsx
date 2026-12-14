import { MoreHorizontal } from 'lucide-react'
import { Fragment } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { getSupplierCodeActions, type SupplierCodeAction } from '../utils/supplier-code-actions'

const NAMES: Record<SupplierCodeAction, string> = {
  edit: 'Sửa', setDefault: 'Đặt mặc định', stop: 'Ngưng', reopen: 'Mở lại', approve: 'Duyệt', delete: 'Xóa',
}

interface Props {
  pair: ProductSupplierCode
  onAction: (action: SupplierCodeAction, pair: ProductSupplierCode) => void
}

/**
 * Menu thao tác một dòng. Chỉ VẼ mục được phép (`getSupplierCodeActions`) và báo ra `onAction`; mutation, chặn bấm đúp và
 * hộp xác nhận / hộp ngưng nằm ở tab (`useSupplierCodeRowHandlers`) để mọi dòng dùng chung một bộ. Backend vẫn là chốt chặn.
 */
export function ProductSupplierCodeRowActions({ pair, onAction }: Props) {
  const { can } = usePermission()
  const actions = getSupplierCodeActions(pair, can)
  if (actions.length === 0) return null
  const label = `${pair.supplier_code} ${pair.supplier_item_code || ''}`.trim()

  return (
    <span onClick={(event) => event.stopPropagation()}>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button type="button" variant="ghost" size="icon" className="size-8" aria-label={`Thao tác cặp ${label}`}>
            <MoreHorizontal className="size-4" aria-hidden />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          {actions.map((action) => (
            <Fragment key={action}>
              {action === 'delete' && <DropdownMenuSeparator />}
              <DropdownMenuItem className={action === 'delete' ? 'text-destructive' : undefined} onSelect={() => onAction(action, pair)}>
                {NAMES[action]}
              </DropdownMenuItem>
            </Fragment>
          ))}
        </DropdownMenuContent>
      </DropdownMenu>
    </span>
  )
}
