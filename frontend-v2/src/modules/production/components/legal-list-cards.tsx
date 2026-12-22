import { ChevronRight } from 'lucide-react'
import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalExpiringRow, LegalNameListItem } from '../types/legal'
import { DaysLeftCell } from './expiry-cells'
import { ExpiryStateBadge, LegalActiveBadge, LegalCategoryBadge } from './legal-state-badge'

/** Khung chung của các thẻ: tên bên trái, nhãn tình trạng bên phải, các dòng phụ ở dưới, mũi tên mở chi tiết. */
export function CardShell({ title, badge, children }: { title: string; badge?: ReactNode; children: ReactNode }) {
  return (
    <div className="flex items-center gap-2">
      <div className="min-w-0 flex-1 space-y-1.5">
        <div className="flex items-start gap-2">
          <span className="line-clamp-2 min-w-0 flex-1 text-[15px] leading-snug font-semibold break-words text-foreground">{title}</span>
          {badge && <span className="shrink-0">{badge}</span>}
        </div>
        {children}
      </div>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
    </div>
  )
}

/**
 * Một TÊN PHÁP LÝ ở khổ điện thoại (duoc-CR-865). Nhãn trạng thái chỉ hiện khi tên đã ngưng, vì gần hết danh sách là đang dùng.
 * Mã do máy sinh (`LN-…`) không đưa lên thẻ: nó dài, chiếm trọn một dòng mà chỉ để đối chiếu; xem ở trang chi tiết.
 */
export function LegalNameListCard({ item }: { item: LegalNameListItem }) {
  return (
    <CardShell title={item.name} badge={item.is_active ? undefined : <LegalActiveBadge active={false} />}>
      {item.active_ingredient && <p className="line-clamp-2 text-[13px] leading-snug text-muted-foreground">{item.active_ingredient}</p>}
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted-foreground">
        <LegalCategoryBadge category={item.category} label={item.category_label} />
        <span className={cn(item.record_count === 0 && 'text-warning')}>{item.record_count > 0 ? `${item.record_count} hồ sơ` : 'Chưa có hồ sơ'}</span>
        <span aria-hidden>·</span>
        <span>{item.product_count > 0 ? `${item.product_count} mã` : 'Chưa gắn mã'}</span>
      </div>
    </CardShell>
  )
}

/** Một GIẤY sắp hết hạn ở khổ điện thoại (duoc-CR-865): tên và tình trạng, loại giấy và số giấy, rồi ngày hết hạn kèm số ngày còn lại. */
export function LegalExpiringCard({ row }: { row: Omit<LegalExpiringRow, 'record_no'> }) {
  return (
    <CardShell title={row.legal_name} badge={<ExpiryStateBadge state={row.state} label={row.state_label} />}>
      <p className="text-[13px] leading-snug break-words text-muted-foreground">{[row.doc_type_label, row.doc_no].filter(Boolean).join(' · ')}</p>
      <div className="flex flex-wrap items-center gap-x-2 text-xs text-muted-foreground">
        <span className="tabular-nums">{row.valid_to ? `Hết hạn ${formatDate(row.valid_to)}` : 'Chưa ghi ngày hết hạn'}</span>
        <DaysLeftCell days={row.days_left} state={row.state} />
        {row.affected_products ? <span>{row.affected_products} mã bị ảnh hưởng</span> : null}
      </div>
      {row.renewal_note && <p className="line-clamp-2 text-xs text-muted-foreground">Gia hạn: {row.renewal_note}</p>}
    </CardShell>
  )
}
