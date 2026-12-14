import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import type { AdvanceSettlement } from '../types/advance-request'

/**
 * Khối "Đã tạm ứng" trên chi tiết phiếu đề nghị thanh toán: các phiếu đề nghị tạm ứng của đơn được cấn trừ trên phiếu, và
 * kết quả còn phải thanh toán hay phải hoàn lại cho công ty. Phiếu không cấn trừ tạm ứng nào thì khối tự ẩn.
 */
export function PaymentRequestAdvanceCard({ settlement }: { settlement?: AdvanceSettlement }) {
  if (!settlement || settlement.items.length === 0) return null
  const refund = settlement.refund_to_company > 0.01

  return (
    <Card className="gap-4 py-4">
      <CardHeader className="min-h-9 border-b px-4 pb-3!">
        <CardTitle className="text-base text-navy dark:text-foreground">Đã tạm ứng</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 px-4">
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Phiếu tạm ứng</TableHead>
                <TableHead>Ngày</TableHead>
                <TableHead>Diễn giải</TableHead>
                <TableHead className="text-right">Số tiền tạm ứng</TableHead>
                <TableHead className="text-right">Cấn trừ trên phiếu này</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {settlement.items.map((item) => (
                <TableRow key={item.advance_id}>
                  <TableCell>
                    <Link
                      className="font-medium text-primary hover:underline"
                      to={appRoutes.finance.advanceRequestDetail(item.advance_id)}
                    >
                      {item.code}
                    </Link>
                  </TableCell>
                  <TableCell>{formatDate(item.request_date)}</TableCell>
                  <TableCell className="whitespace-normal">{item.content}</TableCell>
                  <TableCell className="text-right tabular-nums">{formatMoney(item.advance_total)}</TableCell>
                  <TableCell className="text-right font-semibold tabular-nums">{formatMoney(item.amount)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
        <dl className="ml-auto grid max-w-sm gap-1 text-sm tabular-nums">
          <div className="flex justify-between gap-4">
            <dt className="text-muted-foreground">Tổng đã tạm ứng</dt>
            <dd>{formatMoney(settlement.advance_total)} đ</dd>
          </div>
          <div className="flex justify-between gap-4 border-t pt-1 font-semibold">
            <dt>{refund ? 'Phải hoàn lại cho công ty' : 'Còn lại phải thanh toán'}</dt>
            <dd className={refund ? 'text-destructive' : undefined}>
              {formatMoney(refund ? settlement.refund_to_company : settlement.remaining_to_pay)} đ
            </dd>
          </div>
        </dl>
      </CardContent>
    </Card>
  )
}
