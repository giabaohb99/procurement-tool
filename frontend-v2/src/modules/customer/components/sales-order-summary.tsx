import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ClipboardList, CreditCard, Truck, UserRound, type LucideIcon } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import type { SalesOrder, SalesOrderDraft } from '../types/sales-order'
import { salesOrderStatusTone } from '../utils/sales-order-rules'
import { CrmStatusPill } from './crm-status-pill'

interface SalesOrderSummaryProps {
  order?: SalesOrder
  draft: SalesOrderDraft
  /** Giá trị tạm tính khi đơn đang sửa (máy chủ tính lại lúc lưu). */
  previewAmount: number
  editable: boolean
  canReadCustomer: boolean
}

function Section({ icon: Icon, title, children }: { icon: LucideIcon; title: string; children: ReactNode }) {
  return (
    <section className="space-y-2 border-t pt-3 first:border-t-0 first:pt-0">
      <h3 className="flex items-center gap-2 text-sm font-medium">
        <Icon className="size-4 text-primary" />
        {title}
      </h3>
      <dl className="space-y-1.5 text-sm">{children}</dl>
    </section>
  )
}

function Row({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-3">
      <dt className="shrink-0 text-muted-foreground">{label}</dt>
      <dd className="min-w-0 text-right font-medium break-words">{children || <span className="text-muted-foreground">—</span>}</dd>
    </div>
  )
}

/**
 * Khối tóm tắt của trang đơn — gộp Khách hàng · Thanh toán · Giao hàng · Thông tin tóm tắt vào MỘT thẻ (10/12/2026), đứng
 * bên trái cột Trao đổi + Lịch sử thao tác. Chỉ xem: chọn khách nằm ở ô *Tên khách hàng* của thẻ Thông tin chung.
 */
export function SalesOrderSummary({ order, draft, previewAmount, editable, canReadCustomer }: SalesOrderSummaryProps) {
  const amount = editable || !order ? previewAmount : order.amount
  return (
    <Card className="gap-4 py-4">
      <CardHeader className="min-h-9 flex flex-row items-center gap-3 border-b px-4 pb-3!">
        <CardTitle className="text-base text-navy dark:text-foreground">Tóm tắt đơn hàng</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 px-4">
        <Section icon={ClipboardList} title="Thông tin tóm tắt">
          <Row label="Số đơn hàng">{order?.code ?? <span className="text-muted-foreground">Tự sinh khi lưu</span>}</Row>
          <Row label="Ngày yêu cầu">{formatDate(draft.order_date)}</Row>
          <Row label={editable ? 'Giá trị (tạm tính)' : 'Giá trị đơn hàng'}>{formatMoney(amount) || '0'}</Row>
          <Row label="Tình trạng">
            {order ? <CrmStatusPill tone={salesOrderStatusTone(order.status)} label={order.status_label ?? ''} /> : 'Mới'}
          </Row>
        </Section>

        <Section icon={UserRound} title="Khách hàng">
          <Row label="Tên">
            {draft.customer_id && canReadCustomer ? (
              <Link className="text-primary underline-offset-2 hover:underline" to={appRoutes.customer.customerDetail(draft.customer_id)}>
                {draft.customer_name}
              </Link>
            ) : (
              draft.customer_name
            )}
          </Row>
          <Row label="Mã">{draft.customer_code}</Row>
          <Row label="Liên hệ">{draft.contact_name}</Row>
        </Section>

        <Section icon={CreditCard} title="Thanh toán">
          <Row label="Hạn thanh toán">
            {order?.payment_due ? formatDate(order.payment_due) : draft.payment_days ? `Ngày đặt + ${draft.payment_days} ngày` : ''}
          </Row>
          <Row label="Thực thu">{formatMoney(order?.paid_amount ?? 0) || '0'}</Row>
          <Row label="Còn phải thu">{formatMoney(order?.remaining_amount ?? amount) || '0'}</Row>
        </Section>

        <Section icon={Truck} title="Giao hàng">
          <Row label="Ngày sẵn kho NCC">{formatDate(draft.production_due)}</Row>
          <Row label="Hạn giao hàng">{formatDate(draft.delivery_due)}</Row>
          <Row label="Người nhận">{draft.receiver_name}</Row>
          <Row label="Điện thoại">{draft.receiver_phone}</Row>
          <Row label="Địa chỉ">{draft.delivery_address}</Row>
        </Section>
      </CardContent>
    </Card>
  )
}
