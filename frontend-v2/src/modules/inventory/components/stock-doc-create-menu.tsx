import { ChevronDown, Plus } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_DOC_TYPE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { cn } from '@/shared/utils/cn'
import { buildDocForWarehouseUrl } from '../utils/stock-doc-prefill'

interface StockDocCreateMenuProps {
  /** Kho điền sẵn vào phiếu mới (tab Phiếu kho của màn chi tiết kho); bỏ trống = phiếu trống. */
  warehouse?: { id: number; company_id?: number | null }
  label?: string
  className?: string
}

/** Nút *Tạo phiếu* xổ ra các loại phiếu; người thiếu `stock_doc.create` không thấy nút. */
export function StockDocCreateMenu({ warehouse, label = 'Tạo phiếu', className }: StockDocCreateMenuProps) {
  const navigate = useNavigate()
  const { can } = usePermission()
  if (!can('stock_doc', 'create')) return null
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button type="button" className={cn(className)}>
          <Plus className="size-4" />
          {label}
          <ChevronDown className="size-4" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        {STOCK_DOC_TYPE.map((option) => {
          const docType = Number(option.value)
          return (
            <DropdownMenuItem
              key={option.value}
              onSelect={() =>
                navigate(warehouse ? buildDocForWarehouseUrl(docType, warehouse) : appRoutes.inventory.stockDocNew(docType))
              }
            >
              {option.label}
            </DropdownMenuItem>
          )
        })}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
