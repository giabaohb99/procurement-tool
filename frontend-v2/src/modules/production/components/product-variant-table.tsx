import { X } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import type { ProductBatchCheckResult } from '../api/product-batch-api'
import { normalizeProductCode, PRODUCT_CODE_MAX_LENGTH } from '../utils/product-code'
import { findRepeatedCodes, type VariantRow } from '../utils/product-variants'

const GRID = 'grid gap-x-3 gap-y-2 @2xl:grid-cols-[minmax(0,11rem)_11rem_minmax(0,1fr)_2rem]'

interface ProductVariantTableProps {
  rows: VariantRow[]
  checks: ProductBatchCheckResult[]
  onEdit: (key: string, patch: { code?: string; name?: string }) => void
  onRemove: (key: string) => void
}

const ProductLink = ({ product }: { product: { id: number; code: string } }) => (
  <Link to={appRoutes.production.productDetail(product.id)} target="_blank" rel="noreferrer" className="font-semibold underline">{product.code}</Link>
)

/** Các mã sẽ tạo, mỗi dòng một mã, sửa thẳng tại dòng; trùng thì báo ngay dưới dòng đó (duoc-CR-888). */
export function ProductVariantTable({ rows, checks, onEdit, onRemove }: ProductVariantTableProps) {
  const repeated = findRepeatedCodes(rows)
  return (
    <div className="overflow-hidden rounded-lg border">
      <div className={`${GRID} bg-muted/50 px-3 py-2 text-xs font-medium text-muted-foreground @max-2xl:hidden`}>
        <span>Khác nhau</span><span>Mã hàng</span><span>Tên hàng</span>
      </div>
      <ul className="divide-y @2xl:border-t">
        {rows.map((row, index) => {
          const check = checks[index]
          const isRepeated = repeated.includes(row.code)
          return (
            <li key={row.key} className="px-3 py-2.5">
              <div className={`${GRID} relative items-center`}>
                <span className="text-sm font-medium break-words @max-2xl:pr-9">{row.label}</span>
                <Input aria-label={`Mã hàng của ${row.label}`} value={row.code} maxLength={PRODUCT_CODE_MAX_LENGTH} placeholder="Mã hàng" autoComplete="off"
                  aria-invalid={isRepeated || Boolean(check?.taken)} onChange={(e) => onEdit(row.key, { code: normalizeProductCode(e.target.value) })} />
                <Input aria-label={`Tên hàng của ${row.label}`} value={row.name} maxLength={255} placeholder="Tên hàng" autoComplete="off" title={row.name}
                  onChange={(e) => onEdit(row.key, { name: e.target.value })} />
                <Button type="button" variant="ghost" size="icon-sm" aria-label={`Bỏ dòng ${row.label}`} title="Không tạo mã này"
                  className="text-muted-foreground @max-2xl:absolute @max-2xl:-top-1 @max-2xl:right-0" onClick={() => onRemove(row.key)}><X /></Button>
              </div>
              {isRepeated && <p className="mt-1 text-xs text-destructive" role="alert">Mã này lặp với dòng khác.</p>}
              {check?.taken && <p className="mt-1 text-xs text-destructive" role="alert">Mã đã có: <ProductLink product={check.taken} /> {check.taken.name}</p>}
              {check && check.similar.length > 0 && (
                <p className="mt-1 text-xs text-amber-700 dark:text-amber-300" role="status">
                  Giống hệt thuộc tính của {check.similar.map((p, i) => <span key={p.id}>{i > 0 && ', '}<ProductLink product={p} /></span>)}
                </p>
              )}
            </li>
          )
        })}
      </ul>
    </div>
  )
}
