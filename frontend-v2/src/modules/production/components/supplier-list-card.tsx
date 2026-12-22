import { ChevronRight } from 'lucide-react'

import { ratioToPercentInput } from '@/shared/crud'
import { cn } from '@/shared/utils/cn'
import { formatPercent } from '@/shared/utils/format-money'
import type { Supplier } from '../types/supplier'

const tagClass = 'shrink-0 rounded px-1.5 py-px text-[11px] font-medium'

/**
 * Một NHÀ CUNG CẤP ở khổ điện thoại — `CrudConfig.mobileCard` của màn Nhà cung cấp (duoc-CR-855). Bảng 11 cột trên máy 390px chỉ
 * thấy tên viết tắt, phần còn lại nằm sau cuộn ngang.
 *
 * Gọn, chỉ giữ thứ PHÂN BIỆT được nhà này với nhà khác (anh Được 22/12/2026 chê bản đầu rườm):
 * (1) tên viết tắt + nhãn đặc biệt (Nơi gia công, Vận chuyển, Nhà máy nội bộ) + *Ngừng giao dịch* khi ngừng; nhà đang giao dịch và
 * nhà cung cấp hàng hóa là trường hợp thường nên KHÔNG gắn nhãn, đỡ nhiễu; (2) tên pháp lý hai dòng; (3) một dòng điều khoản: VAT ·
 * thanh toán · MST; (4) một dòng liên hệ: người · điện thoại; (5) địa chỉ một dòng. Dòng nào rỗng bỏ hẳn. Không lồng liên kết gọi
 * điện: cả thẻ là một nút mở chi tiết.
 */
export function SupplierListCard({ supplier }: { supplier: Supplier }) {
  const vat = supplier.vat === null || supplier.vat === undefined ? '' : `VAT ${formatPercent(ratioToPercentInput(supplier.vat))}`
  const terms = [vat, supplier.payment_terms, supplier.tax_code ? `MST ${supplier.tax_code}` : ''].filter(Boolean)
  const contact = [supplier.contact_person, supplier.phone].map((v) => v?.trim()).filter(Boolean)
  const address = supplier.address?.trim() ?? ''

  return (
    <div className="flex items-center gap-2">
      <div className="min-w-0 flex-1 space-y-1">
        <div className="flex min-w-0 flex-wrap items-center gap-1.5">
          <span className="mr-0.5 truncate font-mono text-[13px] font-semibold tracking-tight text-primary">{supplier.code}</span>
          {supplier.is_processor && <span className={cn(tagClass, 'bg-primary/10 text-primary')}>Nơi gia công</span>}
          {supplier.supplier_type === 'transport' && <span className={cn(tagClass, 'bg-sky-50 text-sky-700 dark:bg-sky-950 dark:text-sky-300')}>Vận chuyển</span>}
          {supplier.is_internal && <span className={cn(tagClass, 'bg-violet-50 text-violet-700 dark:bg-violet-950 dark:text-violet-300')}>Nhà máy nội bộ</span>}
          {!supplier.is_active && <span className={cn(tagClass, 'ml-auto bg-muted text-muted-foreground')}>Ngừng giao dịch</span>}
        </div>
        <p className="line-clamp-2 text-[15px] leading-snug font-semibold break-words text-foreground">{supplier.name}</p>
        {terms.length > 0 && <p className="text-[13px] leading-snug text-muted-foreground">{terms.join(' · ')}</p>}
        {contact.length > 0 && <p className="text-[13px] leading-snug text-foreground/80">{contact.join(' · ')}</p>}
        {address && (
          <p className="truncate text-xs leading-snug text-muted-foreground" title={address}>
            {address}
          </p>
        )}
      </div>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
    </div>
  )
}
