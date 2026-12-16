import { ArrowRightLeft, Building2 } from 'lucide-react'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { Badge } from '@/shared/ui/badge'
import { Checkbox } from '@/shared/ui/checkbox'
import { SupplierCodeStatusBadge } from './supplier-code-status-badge'
import { CardField, CardFields } from './product-card-fields'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { SupplierCodeFactorText } from './supplier-code-factor-text'
import { supplierCodeProductHref } from '../utils/supplier-code-links'

interface Props {
  pair: ProductSupplierCode
  /** Màn Duyệt hiện thêm mã của mình (link) thay vì trạng thái. */
  showProduct?: boolean
  /** Có = dòng tick được; ô tick nằm trong thẻ. */
  checked?: boolean
  onToggle?: () => void
  /** Menu thao tác (tab): nút ba chấm ở góc phải đầu thẻ, không lồng trong vùng bấm nào khác. */
  actions?: ReactNode
}

/**
 * Thẻ một cặp ở khổ hẹp (thay bảng dưới 768px; duoc-CR-834 dựng lại theo thứ bậc). Đầu: ô tick, nhà cung cấp (đậm), menu thao tác;
 * dưới đó mã bên họ (chữ đơn cách) + nhãn trạng thái + nhãn Mặc định; thân: lưới quy đổi, tình trạng hàng, tên hàng bên họ (cả hàng);
 * màn Duyệt thêm liên kết mã của mình. Mục trống bị bỏ.
 */
export function SupplierCodeCard({ pair, showProduct, checked, onToggle, actions }: Props) {
  return (
    <div className="flex items-start gap-2.5 text-sm">
      {onToggle && (
        <Checkbox
          className="mt-1"
          checked={checked}
          onCheckedChange={onToggle}
          aria-label={`Chọn ${pair.supplier_code} ${pair.supplier_item_code}`.trim()}
        />
      )}
      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex items-start justify-between gap-1">
          <p className="flex min-w-0 items-center gap-1.5 font-semibold">
            <Building2 className="size-4 shrink-0 text-muted-foreground" aria-hidden />
            <span className="min-w-0 break-words [overflow-wrap:anywhere]">{pair.supplier_code}</span>
          </p>
          {actions && <span className="-mr-1 -mt-1 shrink-0">{actions}</span>}
        </div>
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          {pair.supplier_item_code && <span className="min-w-0 break-all font-mono text-xs">{pair.supplier_item_code}</span>}
          {!showProduct && <SupplierCodeStatusBadge pair={pair} />}
          {pair.is_default && <Badge variant="outline">Mặc định</Badge>}
        </div>
        {showProduct && (
          <Link to={supplierCodeProductHref(pair)} className="block break-words text-primary hover:underline">
            {pair.product_code} {pair.product_name}
          </Link>
        )}
        {pair.supplier_name && pair.supplier_name !== pair.supplier_code && (
          <p className="break-words text-xs text-muted-foreground [overflow-wrap:anywhere]">{pair.supplier_name}</p>
        )}
        <div className="flex items-center gap-2 rounded-md border border-primary/25 bg-primary/5 px-2.5 py-2">
          <ArrowRightLeft className="size-4 shrink-0 text-primary" aria-hidden />
          <div className="min-w-0">
            <p className="text-[11px] leading-4 text-muted-foreground">Quy đổi</p>
            <SupplierCodeFactorText theirUnit={pair.supplier_unit_name} factor={pair.conversion_factor} stockUnit={pair.stock_unit_name} className="block text-base leading-6" />
          </div>
        </div>
        <CardFields className="rounded-md bg-muted/40 p-2.5">
          <CardField label="Tình trạng hàng">{pair.stock_condition_label}</CardField>
          <CardField label="Tên hàng bên họ" wide>{pair.supplier_item_name}</CardField>
        </CardFields>
      </div>
    </div>
  )
}
