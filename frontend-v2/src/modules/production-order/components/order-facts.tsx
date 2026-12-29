import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { formatDate, formatDateTimeSeconds } from '@/shared/utils/format-date'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useOrderPayables } from '../hooks/use-production-orders'
import type { OrderRequestInfo, ProductionOrderDetail } from '../types/production-order'
import { earliestNeed } from '../utils/due-note'
import { formatQty } from '../utils/format-qty'
import { FieldGroup, PlainField } from './detail-fields'
import { OrderWarningBadge } from './order-status-badge'

const NONE = 'Chưa có'

/** Phần của dòng mà các số chỉ xem cần; dòng đã lưu và dòng đang gõ đều có. */
export interface FactLine {
  product_code: string
  request_line_id: number | null
  request_code: string
  request_info?: OrderRequestInfo | null
  need_date?: string | null
  wish_processor_name: string
  brand_name?: string
}

const unique = (values: (string | null | undefined)[]) => [...new Set(values.filter((value): value is string => Boolean(value)))]

/**
 * Các số chỉ xem của thẻ *Thông tin chung*, dùng chung cho trang tạo, đơn nháp và đơn đã gửi (plan điều 72): trường nào
 * chưa có giá trị vẫn hiện nhãn và ghi *Chưa có*, chỉ dòng *Tách từ đơn* được ẩn. Số lấy theo dòng đang có trên màn nên
 * đơn nháp thêm, bỏ dòng là đổi theo. Trang tạo chưa có đơn thì chỉ có phần suy được từ dòng.
 */
export function OrderFacts({
  lines,
  processorName,
  order,
}: {
  lines: FactLine[]
  /** Nơi gia công đang chọn trên màn (đơn nháp có thể đang đổi mà chưa lưu). */
  processorName: string
  order?: ProductionOrderDetail
}) {
  const { can } = usePermission()
  const infos = lines.map((line) => line.request_info)
  const brands = unique([...infos.map((info) => info?.brand_name), ...lines.map((line) => line.brand_name)])
  const need = earliestNeed(lines)

  return (
    <FieldGroup title="Nguồn gốc và tiến độ" aside="Chỉ xem" className="lg:grid-cols-3">
      <PlainField label="Từ yêu cầu">
        <RequestLinks lines={lines} requests={order?.requests ?? []} newTab={!order} />
      </PlainField>
      <PlainField label="Thương hiệu" emptyText={NONE}>
        {brands.join(', ')}
      </PlainField>
      <PlainField label="Người lập yêu cầu" emptyText={NONE}>
        {unique(infos.map((info) => info?.requester_name)).join(', ')}
      </PlainField>
      {order?.split_from && (
        <PlainField label="Tách từ đơn">
          <Link className="text-primary hover:underline" to={appRoutes.production.orderDetail(order.split_from.id)}>
            {order.split_from.code}
          </Link>
        </PlainField>
      )}
      {order && (
        //  Máy chủ chưa trả giờ lập thì chỉ có ngày đơn.
        <PlainField label="Ngày giờ lập đơn">{formatDateTimeSeconds(order.created_at ?? order.order_date)}</PlainField>
      )}
      <PlainField label="Yêu cầu sẵn kho" emptyText={NONE}>
        {formatDate(need)}
      </PlainField>
      {order && <OrderProgressFacts order={order} />}
      <PlainField label="Kiểm tra NCC">{processorCheck(lines, processorName)}</PlainField>
      {order && (
        <PlainField label="Có hóa đơn chưa nhận về" emptyText={NONE}>
          {formatQty(order.qty_invoiced_not_received_total)}
        </PlainField>
      )}
      {order && can(PRODUCTION_ENTITY.price, 'read') && <VatRate orderId={order.id} />}
    </FieldGroup>
  )
}

function OrderProgressFacts({ order }: { order: ProductionOrderDetail }) {
  const sum = (key: 'qty_received' | 'qty_ordered') => order.lines.reduce((total, line) => total + Number(line[key]), 0)
  const received = `đã nhận ${formatQty(sum('qty_received'))}/${formatQty(sum('qty_ordered'))}`
  return (
    <>
      <PlainField label="Ngày đủ duyệt 7 bộ phận" emptyText={NONE}>
        {formatDate(order.approved_at)}
      </PlainField>
      <PlainField label="Ngày đủ NVL theo bộ phận" emptyText={NONE}>
        {formatDate(order.material_ready_all_date)}
      </PlainField>
      <PlainField label="Ngày nơi gia công nhập kho gần nhất" emptyText={NONE}>
        {formatDate(order.last_receipt_date)}
      </PlainField>
      <PlainField label="Ngày nhận hàng về gần nhất">
        {order.last_return_date ? (
          `${formatDate(order.last_return_date)}, ${received}`
        ) : (
          <span className="font-normal text-muted-foreground">
            {NONE}, {received}
          </span>
        )}
      </PlainField>
      <PlainField label="Số ngày gửi NCC" emptyText={NONE}>
        {order.delay_days != null && (
          <span className="flex flex-wrap items-center gap-2">
            {order.sent_date ? `${order.delay_days} ngày sau ngày lập đơn` : `Đã ${order.delay_days} ngày chưa gửi`}
            <OrderWarningBadge warning={order.warning} />
          </span>
        )}
      </PlainField>
    </>
  )
}

/** Nơi gia công của đơn so với nơi Kinh doanh đề xuất ở từng dòng yêu cầu. */
function processorCheck(lines: FactLine[], processorName: string): ReactNode {
  if (!lines.some((line) => line.request_line_id != null)) return 'Không có yêu cầu'
  const wished = lines.filter((line) => line.request_line_id != null && line.wish_processor_name)
  if (wished.length === 0) return 'Yêu cầu không đề xuất nơi nào'
  if (!processorName) return <span className="font-normal text-muted-foreground">Chưa chọn nơi gia công</span>
  const different = unique(wished.filter((line) => line.wish_processor_name !== processorName).map((line) => line.product_code))
  return different.length === 0 ? (
    'Đúng'
  ) : (
    <span className="text-amber-700 dark:text-amber-400">Khác nơi đề xuất: {different.join(', ')}</span>
  )
}

function RequestLinks({
  lines,
  requests,
  newTab,
}: {
  lines: FactLine[]
  requests: ProductionOrderDetail['requests']
  /** Trang tạo mở thẻ mới để không mất phần đang nhập. */
  newTab: boolean
}) {
  const { can } = usePermission()
  const canOpen = can(PRODUCTION_ENTITY.request, 'read')
  const codes = unique(lines.map((line) => line.request_code))
  if (codes.length === 0) return 'Lập trực tiếp'
  return codes.map((code, index) => {
    const id =
      requests.find((request) => request.code === code)?.id ??
      lines.find((line) => line.request_code === code && line.request_info)?.request_info?.request_id
    return (
      <span key={code}>
        {index > 0 && ', '}
        {id && canOpen ? (
          <Link className="text-primary hover:underline" to={appRoutes.production.requestDetail(id)} target={newTab ? '_blank' : undefined}>
            {code}
          </Link>
        ) : (
          code
        )}
      </span>
    )
  })
}

/** Thuế suất nằm cùng gói công nợ (cùng khóa bộ đệm với thẻ Công nợ), chỉ người xem được giá mới gọi. */
function VatRate({ orderId }: { orderId: number }) {
  const { data } = useOrderPayables(orderId)
  return (
    <PlainField label="Thuế suất nơi gia công" emptyText={NONE}>
      {data && (Number(data.vat_rate) > 0 ? `${formatQty(Number(data.vat_rate) * 100)}%` : 'Không tính thuế')}
    </PlainField>
  )
}
