import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatQuantity } from '@/shared/utils/format-money'
import { useProductPackaging } from '../hooks/use-product-related'
import { formatPerUnit } from '../utils/format-per-unit'
import { ProductCardRow } from './product-card-row'

/**
 * Phần bao bì của khối **Định mức thành phẩm** cho vật tư bao bì và mã chưa gắn loại (12/12/2026: khối *Bao bì và định mức* đã gộp
 * vào *Định mức thành phẩm*; hàng hóa thành phẩm xem ở `ProductFinishedBomBlock`). Mã chai / nắp / nhãn / nhãn thùng / thùng và quy cách thùng đọc từ **Định mức bao bì**
 * (sửa ở màn đó, không sửa ở đây); chất liệu, kích thước, ảnh là của chính từng mã vật tư. Vật tư bao bì thì thấy ngược lại:
 * các thành phẩm đang dùng mã này.
 */
export function ProductPackagingBlock({ productId }: { productId: number }) {
  const { data, isLoading, isError } = useProductPackaging(productId)
  if (isLoading) return <Skeleton className="h-32 w-full" />
  if (isError || !data)
    return <p className="text-sm text-muted-foreground">Không tải được định mức bao bì.</p>

  const empty = !data.has_bom && data.linked.length === 0 && data.used_in.length === 0
  if (empty) {
    return (
      <p className="text-sm text-muted-foreground">
        Mã này chưa có định mức bao bì và chưa thành phẩm nào dùng. Khai định mức ở màn{' '}
        <Link
          className="text-primary underline-offset-4 hover:underline"
          to={appRoutes.procurement.packagingBoms}
        >
          Định mức bao bì
        </Link>
        .
      </p>
    )
  }

  return (
    <div className="space-y-5">
      {data.has_bom && (
        <section className="space-y-3">
          <div className="flex flex-wrap items-baseline justify-between gap-2 border-b pb-1">
            <h3 className="text-xs font-semibold tracking-wider text-muted-foreground uppercase">
              Thành phần định mức
            </h3>
            <span className="text-sm">
              Quy cách thùng:{' '}
              <b>
                {data.carton_qty > 0 ? `${formatQuantity(data.carton_qty)} / thùng` : 'chưa khai'}
              </b>
            </span>
          </div>
          <ul className="divide-y">
            {data.parts.map((p) => (
              <ProductCardRow
                key={`${p.role}-${p.code}`}
                card={p}
                tag={p.role_label}
                aside={
                  <span className="text-right text-sm tabular-nums">
                    <span className="block text-xs text-muted-foreground">
                      Số dùng / 1 thành phẩm
                    </span>
                    {p.qty_per_unit == null ? 'chưa tính được' : formatPerUnit(p.qty_per_unit)}
                  </span>
                }
              />
            ))}
          </ul>
        </section>
      )}
      {data.linked.length > 0 && (
        <section className="space-y-3">
          <h3 className="border-b pb-1 text-xs font-semibold tracking-wider text-muted-foreground uppercase">
            Vật tư liên kết khác
          </h3>
          <p className="text-xs text-muted-foreground">
            Vật tư khai ô Mã HH liên kết trỏ về mã này nhưng chưa nằm trong định mức bao bì (túi,
            hộp, nhãn phụ...).
          </p>
          <ul className="divide-y">
            {data.linked.map((c) => (
              <ProductCardRow key={c.code} card={c} tag={c.code_type_name} />
            ))}
          </ul>
        </section>
      )}
      {data.used_in.length > 0 && (
        <section className="space-y-3">
          <h3 className="border-b pb-1 text-xs font-semibold tracking-wider text-muted-foreground uppercase">
            Dùng cho thành phẩm
          </h3>
          <ul className="divide-y">
            {data.used_in.map((c) => (
              <ProductCardRow
                key={`${c.source}-${c.code}`}
                card={c}
                tag={c.source === 'bom' ? c.role_label : 'Mã HH liên kết'}
              />
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
