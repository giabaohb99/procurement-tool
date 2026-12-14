import type { ReactNode } from 'react'

import { labelOf, WAREHOUSE_TYPE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import type { WarehouseSite } from '../types/warehouse-site'
import { describeSubStock, sortSubColumns } from '../utils/site-stock'
import { SubKindBadge } from './sub-kind-badge'

interface SiteInfoCardsProps {
  site: WarehouseSite
  /** Kho con đang xem riêng; `null` là đang xem tất cả. */
  selectedSubId: number | null
  onSelectSub: (subId: number) => void
  /** Bỏ trống thì không có nút *Sửa kho con* (người thiếu quyền sửa, kho hệ thống). */
  onEditSubs?: () => void
  /** Ô *Thủ kho* (chỉ đọc kèm nút gán, D9); bỏ trống thì không có dòng này (người thiếu `role.read`). */
  keepers?: ReactNode
}

function KeyValue({ items }: { items: [string, ReactNode][] }) {
  return (
    <dl className="grid grid-cols-[120px_minmax(0,1fr)] gap-x-3 gap-y-1.5 text-sm">
      {items.map(([label, value]) => (
        <div key={label} className="contents">
          <dt className="text-xs text-muted-foreground">{label}</dt>
          <dd className="min-w-0 break-words">{value || <span className="text-muted-foreground">-</span>}</dd>
        </div>
      ))}
    </dl>
  )
}

/**
 * Ba thẻ đầu màn Chi tiết kho vật lý (màn 2, bản phác 9): thông tin chung · địa chỉ và liên hệ · kho con (bấm tên để xem riêng
 * tồn của kho con đó, đúng thứ tự cột của bảng tồn).
 */
export function SiteInfoCards({ site, selectedSubId, onSelectSub, onEditSubs, keepers }: SiteInfoCardsProps) {
  const subs = sortSubColumns(site.subs)
  return (
    <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
      <Card className="p-4">
        <h2 className="mb-2 text-sm font-bold">Thông tin chung</h2>
        <KeyValue
          items={[
            ['Mã kho', site.code],
            ['Tên kho', site.name],
            ['Loại địa điểm', site.warehouse_type_label || labelOf(WAREHOUSE_TYPE, String(site.warehouse_type))],
            ['Công ty', site.company_name],
            ...(site.supplier_name ? [['Nhà cung cấp gia công', site.supplier_name] as [string, ReactNode]] : []),
            ['Mã kho kế toán', site.misa_code],
            ['Mã liên kết', site.alias?.split(',').join(', ')],
            ...(keepers ? [['Thủ kho', keepers] as [string, ReactNode]] : []),
          ]}
        />
      </Card>
      <Card className="p-4">
        <h2 className="mb-2 text-sm font-bold">Địa chỉ và liên hệ</h2>
        <KeyValue
          items={[
            ['Địa chỉ', site.address],
            ['Phường / xã', site.ward],
            ['Tỉnh / thành', site.province],
            ['Người nhận hàng', site.contact_name],
            ['Điện thoại', site.contact_phone],
            ['Email', site.contact_email],
            ['Giờ nhận hàng', site.receiving_hours],
            ['Ghi chú giao hàng', site.note],
          ]}
        />
      </Card>
      <Card className="p-4 md:col-span-2 xl:col-span-1">
        <div className="mb-2 flex items-center gap-2">
          <h2 className="text-sm font-bold">Kho con của kho này</h2>
          <span className="flex-1" />
          {onEditSubs && (
            <Button type="button" variant="outline" size="sm" onClick={onEditSubs}>
              Sửa kho con
            </Button>
          )}
        </div>
        {subs.length === 0 ? (
          <p className="text-sm text-muted-foreground">Kho này chưa có kho con nào.</p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-muted-foreground">
                <th className="py-1 font-medium">Kho con</th>
                <th className="py-1 font-medium">Loại</th>
                <th className="py-1 text-right font-medium">Số mã</th>
              </tr>
            </thead>
            <tbody>
              {subs.map((sub) => (
                <tr key={sub.id} className={cn('border-t', sub.id === selectedSubId && 'bg-accent')}>
                  <td className="py-1">
                    <button
                      type="button"
                      className="text-left text-primary hover:underline"
                      onClick={() => onSelectSub(sub.id)}
                      title={`Xem riêng tồn của ${sub.name} (${sub.code})`}
                    >
                      {sub.name}
                    </button>
                    {!sub.uses_stock_ledger && (
                      <Badge variant="outline" className="ml-1 border-dashed font-normal text-muted-foreground">
                        Chưa bật sổ
                      </Badge>
                    )}
                  </td>
                  <td className="py-1">
                    {/* Kho con của kho hệ thống chưa xếp loại (Hàng đang đi đường): nhãn tím của kho hệ thống. */}
                    <SubKindBadge kind={sub.sub_kind === 0 && site.is_system ? 'system' : sub.sub_kind} long />
                  </td>
                  <td className="py-1 text-right text-muted-foreground tabular-nums">{describeSubStock(sub, formatQuantity)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        <p className="mt-2 text-xs text-muted-foreground">
          Bấm tên kho con để xem riêng tồn của kho con đó. Mỗi kho con cũng là một cột ở bảng tồn bên dưới, đúng thứ tự này.
        </p>
      </Card>
    </div>
  )
}
