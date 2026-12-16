import { Check, ChevronRight, ImageIcon } from 'lucide-react'

import { useCrudSourceOptions } from '@/shared/crud/use-crud'
import { PRODUCT_BIZ_STATUS } from '@/shared/constants/statuses'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { Product } from '../types/product'
import { productLegalTone } from '../utils/legal-display'

/** Mã trạng thái kinh doanh "Đang dùng" — các mã khác tô xám để người đọc nhặt ra mã đã ngưng. */
const BIZ_ACTIVE = 1

/** Nhãn trạng thái: ưu tiên chữ máy chủ trả, rơi về bộ mã sinh sẵn, cuối cùng suy từ `is_active` (bản ghi cũ). */
function getBizLabel(p: Product): string {
  if (p.biz_status_label) return p.biz_status_label
  const hit = PRODUCT_BIZ_STATUS.find((o) => o.value === String(p.biz_status))
  if (hit) return hit.label
  return p.is_active ? 'Đang dùng' : 'Ngừng'
}

/**
 * Tên thương hiệu tra từ danh mục thương hiệu đã nạp cho ô lọc nhanh (cùng khóa cache — không thêm lượt gọi mỗi thẻ).
 * Danh mục chưa về hoặc người xem thiếu quyền đọc thì không hiện gì thay vì hiện số id.
 */
function BrandChip({ brandId }: { brandId: number }) {
  const { data } = useCrudSourceOptions({ url: '/api/product-brands' })
  const name = data?.find((o) => o.value === String(brandId))?.label
  if (!name) return null
  return <span className="rounded-full border px-1.5 py-px text-[11px] text-muted-foreground">{name}</span>
}

const chipClass = 'rounded-full border px-1.5 py-px text-[11px] text-muted-foreground'

/** Cặp nhãn mờ / giá trị vừa trên MỘT dòng, cắt "…" khi dài (xem đủ ở trang chi tiết). */
function Fact({ label, children, wide }: { label: string; children: string; wide?: boolean }) {
  return (
    <div className={cn('flex min-w-0 gap-1.5 text-[13px] leading-snug', wide && 'col-span-2')} title={`${label}: ${children}`}>
      <dt className="shrink-0 text-muted-foreground">{label}</dt>
      <dd className="min-w-0 truncate font-medium text-foreground">{children}</dd>
    </div>
  )
}

/**
 * Một SẢN PHẨM / VẬT TƯ ở khổ điện thoại — xem `CrudConfig.mobileCard` (duoc-CR-833, 16/12/2026). Bảng 10 cột (~1400px)
 * trên máy 390px chỉ thấy ảnh + mã, phần còn lại nằm sau cuộn ngang.
 *
 * Bốn vùng, nhịp dọc 6 / 8 / 12px theo cấp: (1) ĐẦU — ô ảnh trái, mã mono đậm + huy hiệu trạng thái ép sang phải, tên đậm
 * hai dòng; (2) CHIP loại mã · phân loại · thương hiệu; (3) LƯỚI hai cột nhãn / giá trị — mục ngắn (ĐVT, hạn dùng, quản lý
 * lô) xếp cạnh nhau, mục dài (thành phẩm, tên hóa đơn, thông số) chiếm cả hàng; (4) CHÂN có đường kẻ mỏng — thiết kế, pháp
 * lý, ngày cập nhật, mũi tên mở chi tiết. Mục rỗng bỏ hẳn (không in gạch, không để lỗ trắng): lưới tự dồn lên.
 *
 * ⚠️ Nhãn pháp lý trên thẻ là nhãn TAY của người phụ trách (duoc-CR-829), không phải kết quả máy tính từ giấy tờ — nên
 * ghi rõ "pháp lý (tay)". Nút ba chấm KHÔNG đưa lên thẻ: thẻ là một `<button>` lớn mở trang chi tiết.
 */
export function ProductListCard({ product }: { product: Product }) {
  const active = (product.biz_status ?? (product.is_active ? BIZ_ACTIVE : 0)) === BIZ_ACTIVE
  const roleLabel = product.item_role ? product.item_role_label : ''
  const hh = [product.hh_code, product.hh_name].filter(Boolean).join(' · ')
  const invoiceName =
    product.invoice_name && product.invoice_name !== product.name ? product.invoice_name : ''
  const hasBrand = Boolean(product.brand_id)
  //  duoc-CR-824 (đợt 3b): hai thông tin của cột *Có định mức* và *Pháp lý* ở bảng; trống khi máy chủ không trả (thiếu quyền pháp lý).
  const legalLabel = product.legal_display_label ?? ''
  const hasBom = product.has_active_bom === true

  const facts: { label: string; value: string; wide?: boolean }[] = [
    { label: 'ĐVT', value: product.unit ?? '' },
    { label: 'HSD', value: product.shelf_life_days ? `${product.shelf_life_days.toLocaleString('vi-VN')} ngày` : '' },
    { label: 'Quản lý lô', value: product.track_lot ? 'Có' : '' },
    { label: 'Thành phẩm', value: hh, wide: true },
    { label: 'Tên hóa đơn', value: invoiceName, wide: true },
    { label: 'Thông số', value: product.specs?.trim() ?? '', wide: true },
  ].filter((f) => f.value)

  const footNotes = [
    product.design_status ? product.design_status_label && `Thiết kế: ${product.design_status_label}` : '',
    product.legal_status ? product.legal_status_label && `Pháp lý (tay): ${product.legal_status_label}` : '',
    product.is_stock_item === false ? 'Không theo dõi tồn' : '',
  ].filter(Boolean)
  const updated = product.updated_at ? `Cập nhật ${formatDate(product.updated_at)}` : ''

  //  Thẻ thưa (chỉ có một mục lưới, không ghi chú chân): mục lẻ thành chip và ngày cập nhật dồn lên hàng chip — khỏi dựng
  //  một khung xám với đúng một dòng và một đường kẻ chân với đúng một ngày, nhìn trơ trọi.
  const sparse = facts.length < 2 && footNotes.length === 0 && facts.every((f) => !f.wide && f.value.length <= 20)
  const gridFacts = sparse ? [] : facts
  const hasChips = Boolean(roleLabel || product.item_group || hasBrand || legalLabel || hasBom || sparse)
  const hasFoot = !sparse && (footNotes.length > 0 || Boolean(updated))

  return (
    <div className="flex items-stretch gap-3">
      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex items-start gap-3">
          <span className="flex size-10 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-muted/60 text-muted-foreground/60">
            {product.thumbnail_url ? (
              <img src={product.thumbnail_url} alt="" className="size-full object-cover" />
            ) : (
              <ImageIcon className="size-5" aria-hidden />
            )}
          </span>
          <div className="min-w-0 flex-1 space-y-1.5">
            <div className="flex min-w-0 items-center gap-2">
              <span className="truncate font-mono text-[13px] font-semibold tracking-tight text-primary">
                {product.code}
              </span>
              <span
                className={cn(
                  'ml-auto shrink-0 rounded-full px-2 py-px text-[11px] font-medium',
                  active
                    ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300'
                    : 'bg-muted text-muted-foreground',
                )}
              >
                {getBizLabel(product)}
              </span>
            </div>
            <span className="line-clamp-2 break-words text-[15px] leading-snug font-semibold text-foreground">
              {product.name}
            </span>
          </div>
        </div>

        {hasChips && (
          <div className="flex flex-wrap items-center gap-1.5">
            {roleLabel && (
              <span className="rounded-full bg-primary/10 px-1.5 py-px text-[11px] font-medium text-primary">
                {roleLabel}
              </span>
            )}
            {product.item_group && <span className={chipClass}>{product.item_group}</span>}
            {hasBrand && <BrandChip brandId={product.brand_id as number} />}
            {hasBom && (
              <span className="inline-flex items-center gap-0.5 rounded-full bg-emerald-50 px-1.5 py-px text-[11px] font-medium text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300">
                <Check className="size-3" aria-hidden /> Có định mức
              </span>
            )}
            {legalLabel && (
              <span className={cn('rounded-full px-1.5 py-px text-[11px] font-medium', TONE_CLASS[productLegalTone(product.legal_display)])}>
                {legalLabel}
              </span>
            )}
            {sparse &&
              facts.map((f) => (
                <span key={f.label} className={chipClass}>
                  {f.label} {f.value}
                </span>
              ))}
            {sparse && updated && <span className="ml-auto text-[11px] text-muted-foreground tabular-nums">{updated}</span>}
          </div>
        )}

        {gridFacts.length > 0 && (
          <dl className="grid grid-cols-2 gap-x-3 gap-y-1 rounded-md bg-muted/40 px-2.5 py-2">
            {gridFacts.map((f) => (
              <Fact key={f.label} label={f.label} wide={f.wide}>
                {f.value}
              </Fact>
            ))}
          </dl>
        )}

        {hasFoot && (
          <p className="flex flex-wrap items-center gap-x-2 gap-y-0.5 border-t pt-2 text-[11px] leading-snug text-muted-foreground">
            {footNotes.map((n) => (
              <span key={String(n)}>{n}</span>
            ))}
            {updated && <span className="ml-auto tabular-nums">{updated}</span>}
          </p>
        )}
      </div>
      <ChevronRight className="size-4 shrink-0 self-center text-muted-foreground" aria-hidden="true" />
    </div>
  )
}
