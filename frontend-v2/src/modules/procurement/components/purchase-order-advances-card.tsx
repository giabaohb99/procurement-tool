import { HandCoins } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
//  Mượn hook + nhãn trạng thái của phân hệ Tài chính, cùng tiền lệ với thẻ "Yêu cầu thanh toán của đơn này".
import { AdvanceRequestStatusBadge } from '@/modules/finance/components/advance-request-status-badge'
import { useOrderAdvances } from '@/modules/finance/hooks/use-advance-requests'
import { appRoutes } from '@/shared/constants/app-routes'
import { useCardCollapse } from '@/shared/hooks/use-card-collapse'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { CardCollapseToggle } from '@/shared/ui/card-collapse'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'

const TITLE = 'Đề nghị tạm ứng của đơn này'

/**
 * Khối tạm ứng trên chi tiết đơn mua hàng: từng phiếu đề nghị tạm ứng của đơn, số đã cấn trừ trên đề nghị thanh toán và số
 * còn cấn trừ được. Chưa có phiếu nào hoặc thiếu quyền đọc thì khối tự ẩn.
 */
export function PurchaseOrderAdvancesCard({ poCode }: { poCode: string }) {
  const { can } = usePermission()
  const canRead = can('advance_request', 'read')
  const { data } = useOrderAdvances(poCode, canRead)
  const collapse = useCardCollapse(TITLE)
  const items = data?.items ?? []

  if (!canRead || !poCode || items.length === 0) return null

  return (
    <Card className="gap-4 py-4">
      <CardHeader className={cn('min-h-9 flex flex-row items-center gap-3 px-4', collapse.open && 'border-b pb-3!')}>
        <CardTitle className="flex items-center gap-2 text-base text-navy dark:text-foreground">
          <HandCoins className="size-4 text-primary" />
          {TITLE}
        </CardTitle>
        {collapse.collapsible && (
          <CardCollapseToggle title={TITLE} open={collapse.open} onToggle={collapse.toggle} className="ml-auto" />
        )}
      </CardHeader>
      <CardContent hidden={!collapse.open} className="px-4">
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Mã phiếu</TableHead>
                <TableHead>Ngày đề nghị</TableHead>
                <TableHead>Người đề nghị</TableHead>
                <TableHead className="text-right">Tạm ứng</TableHead>
                <TableHead className="text-right">Đã cấn trừ</TableHead>
                <TableHead className="text-right">Còn cấn trừ được</TableHead>
                <TableHead>Trạng thái</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {items.map((advance) => (
                <TableRow key={advance.id}>
                  <TableCell>
                    <Link
                      className="font-medium text-primary hover:underline"
                      to={appRoutes.finance.advanceRequestDetail(advance.id)}
                    >
                      {advance.code}
                    </Link>
                  </TableCell>
                  <TableCell>{formatDate(advance.request_date)}</TableCell>
                  <TableCell>{advance.created_by_name}</TableCell>
                  <TableCell className="text-right tabular-nums">{formatMoney(advance.total)}</TableCell>
                  <TableCell className="text-right tabular-nums">{formatMoney(advance.settled_amount)}</TableCell>
                  <TableCell className="text-right font-semibold tabular-nums">
                    {formatMoney(advance.available_amount)}
                  </TableCell>
                  <TableCell>
                    <AdvanceRequestStatusBadge status={advance.status} label={advance.status_label} />
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
        <p className="mt-2 text-xs text-muted-foreground">
          Đã chi tạm ứng {formatMoney(data?.total_paid ?? 0)} đ, còn{' '}
          <b className="text-foreground">{formatMoney(data?.total_available ?? 0)} đ</b> chưa cấn trừ. Số này được đưa vào
          hộp tạo yêu cầu thanh toán của đơn.
        </p>
      </CardContent>
    </Card>
  )
}
