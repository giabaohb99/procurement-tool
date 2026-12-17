import { Badge } from '@/shared/ui/badge'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import type { WarehouseSite } from '../types/warehouse-site'
import { sortSubColumns } from '../utils/site-stock'
import { SubKindBadge } from './sub-kind-badge'

/**
 * Nhãn các kho con của một kho vật lý, đúng thứ tự cột (màn 1). Màu theo loại kho con; kho vật lý ngừng dùng thì mọi nhãn
 * xám kèm nhãn *Ngừng dùng*; kho con chưa bật sổ kho có nhãn *Chưa bật sổ* ngay sau (plan 0.3, màn 1).
 */
export function SubWarehouseBadges({ site }: { site: WarehouseSite }) {
  const sorted = site.is_active ? sortSubColumns(site.subs) : [...site.subs].sort((a, b) => a.sort_order - b.sort_order)
  //  bao-CR-810 rút gọn kho con (bản phác duyệt 16/12): ngăn Dùng được là tồn của chính kho vật lý nên không bày nhãn; chỉ còn các
  //  ngăn riêng Lỗi, Chờ hủy, Giữ hộ. Kho hệ thống vẫn bày đủ.
  const subs = site.is_system ? sorted : sorted.filter((sub) => sub.sub_kind !== SUB_KIND.USABLE)
  const usableOffLedger = !site.is_system && sorted.some((sub) => sub.sub_kind === SUB_KIND.USABLE && !sub.uses_stock_ledger)
  return (
    <span className="flex flex-wrap items-center gap-1">
      {subs.length === 0 && <span className="text-muted-foreground">Chưa có ngăn riêng</span>}
      {usableOffLedger && (
        <Badge variant="outline" className="border-dashed font-normal text-muted-foreground">
          Chưa bật sổ
        </Badge>
      )}
      {subs.map((sub) => (
        <span key={sub.id} className="inline-flex items-center gap-1" title={`Mã kho con ${sub.code}`}>
          <SubKindBadge kind={!site.is_active ? SUB_KIND.SCRAP : sub.sub_kind === 0 && site.is_system ? 'system' : sub.sub_kind}>
            {sub.name}
          </SubKindBadge>
          {!sub.uses_stock_ledger && (
            <Badge variant="outline" className="border-dashed font-normal text-muted-foreground">
              Chưa bật sổ
            </Badge>
          )}
        </span>
      ))}
      {!site.is_active && <SubKindBadge kind={SUB_KIND.SCRAP}>Ngừng dùng</SubKindBadge>}
    </span>
  )
}
