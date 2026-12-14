import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { supplierCodeStatusTone } from '../utils/supplier-code-links'

export function SupplierCodeStatusBadge({ pair }: { pair: Pick<ProductSupplierCode, 'status' | 'status_label'> }) {
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[supplierCodeStatusTone(pair.status)])}>
      {pair.status_label}
    </Badge>
  )
}
