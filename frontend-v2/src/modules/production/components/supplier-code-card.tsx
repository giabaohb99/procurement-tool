import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { Checkbox } from '@/shared/ui/checkbox'
import { SupplierCodeStatusBadge } from './supplier-code-status-badge'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { factorSentence } from '../utils/decimal-format'
import { supplierCodeProductHref } from '../utils/supplier-code-links'

interface Props {
  pair: ProductSupplierCode
  /** Màn Duyệt hiện thêm mã của mình (link) thay vì trạng thái. */
  showProduct?: boolean
  /** Có = dòng tick được; ô tick nằm trong thẻ. */
  checked?: boolean
  onToggle?: () => void
  /** Menu thao tác (tab). */
  actions?: ReactNode
}

/** Thẻ một cặp ở khổ hẹp (thay bảng dưới 768px): nhà cung cấp, mã bên họ, quy đổi, nhãn trạng thái, menu, ô tick. */
export function SupplierCodeCard({ pair, showProduct, checked, onToggle, actions }: Props) {
  return (
    <div className="flex items-start gap-3 text-sm">
      {onToggle && (
        <Checkbox
          className="mt-0.5"
          checked={checked}
          onCheckedChange={onToggle}
          aria-label={`Chọn ${pair.supplier_code} ${pair.supplier_item_code}`.trim()}
        />
      )}
      <div className="min-w-0 flex-1 space-y-1">
        <div className="flex items-center justify-between gap-2">
          <span className="min-w-0 truncate font-medium">
            {pair.supplier_code}
            {pair.supplier_item_code && <span className="font-normal"> · {pair.supplier_item_code}</span>}
          </span>
          {showProduct ? null : <SupplierCodeStatusBadge pair={pair} />}
        </div>
        {pair.supplier_item_name && <p className="break-words text-xs text-muted-foreground">{pair.supplier_item_name}</p>}
        {showProduct && (
          <Link to={supplierCodeProductHref(pair)} className="block break-words text-primary hover:underline">
            {pair.product_code} {pair.product_name}
          </Link>
        )}
        <p className="break-words">{factorSentence(pair.supplier_unit_name, pair.conversion_factor, pair.stock_unit_name)}</p>
        <p className="text-xs text-muted-foreground">
          {pair.stock_condition_label}
          {pair.is_default ? ' · Mặc định' : ''}
        </p>
      </div>
      {actions}
    </div>
  )
}
