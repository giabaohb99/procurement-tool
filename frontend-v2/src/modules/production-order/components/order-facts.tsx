import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTimeSeconds } from '@/shared/utils/format-date'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import type { OrderRequestInfo, ProductionOrderDetail } from '../types/production-order'
import { earliestNeed } from '../utils/due-note'
import { formatQty } from '../utils/format-qty'
import { FieldGroup, PlainField } from './detail-fields'
import { OrderWarningBadge } from './order-status-badge'

const NONE = 'Chưa có'

/** Phần của dòng mà các số chỉ xem cần; dòng đã lưu và dòng đang gõ đều có. */
export interface FactLine {
  product_code: string
  request_code: string
  request_info?: OrderRequestInfo | null
  need_date?: string | null
  wish_processor_name: string
  brand_name?: string
}

const unique = (values: (string | null | undefined)[]) => [...new Set(values.filter((value): value is string => Boolean(value)))]

/**
 * Các số chỉ xem của thẻ *Thông tin chung*, dùng chung cho trang tạo, đơn nháp và đơn đã gửi (plan điều 72, bản mẫu 2.7
 * `ordFacts`): trường chưa có số vẫn hiện nhãn và nói rõ chưa có gì. Số lấy theo dòng đang có trên màn nên đơn nháp thêm,
 * bỏ dòng là đổi theo.
 */
export function OrderFacts({
  lines,
  processorName,
  processorVat,
  order,
}: {
  lines: FactLine[]
  /** Nơi gia công đang chọn trên màn (đơn nháp có thể đang đổi mà chưa lưu). */
  processorName: string
  /** Thuế suất của nơi gia công đang chọn, dạng tỉ lệ. */
  processorVat: string | null | undefined
  order?: ProductionOrderDetail
}) {
  const { can } = usePermission()
  const infos = lines.map((line) => line.request_info)
  const brands = unique([...infos.map((info) => info?.brand_name), ...lines.map((line) => line.brand_name)])
  const need = earliestNeed(lines)

  const direct = !lines.some((line) => line.request_code)
  const noRequest = direct ? 'Không có, đơn lập trực tiếp' : NONE

  return (
    <>
      <FieldGroup title="Nguồn của đơn" aside="Chỉ xem" className="lg:grid-cols-3">
        <PlainField label="Từ yêu cầu" emptyText="Lập trực tiếp">
          {!direct && <RequestLinks lines={lines} requests={order?.requests ?? []} newTab={!order} />}
        </PlainField>
        <PlainField label="Thương hiệu" emptyText={noRequest}>
          {brands.join(', ')}
        </PlainField>
        <PlainField label="Người lập yêu cầu" emptyText={noRequest}>
          {unique(infos.map((info) => info?.requester_name)).join(', ')}
        </PlainField>
        <PlainField label="Yêu cầu sẵn kho" emptyText={noRequest}>
          {formatDate(need)}
        </PlainField>
        {/*  Máy chủ chưa trả giờ lập thì chỉ có ngày đơn. */}
        <PlainField label="Ngày giờ lập đơn" emptyText="Máy ghi khi lưu">
          {formatDateTimeSeconds(order?.created_at ?? order?.order_date)}
        </PlainField>
        <PlainField label="Tách từ đơn" emptyText="Không">
          {order?.split_from && (
            <Link className="text-primary hover:underline" to={appRoutes.production.orderDetail(order.split_from.id)}>
              {order.split_from.code}
            </Link>
          )}
        </PlainField>
      </FieldGroup>
      <FieldGroup title="Theo dõi" aside="Chỉ xem" className="lg:grid-cols-3">
        <ProgressFacts order={order} />
        <PlainField label="Kiểm tra NCC" emptyText="Không có nơi đề xuất">
          {processorCheck(lines, processorName)}
        </PlainField>
        {/*  Máy chủ chỉ trả ô này cho người xem được đơn giá của đơn. Trang tạo chưa có đơn thì chỉ xét khóa của người lập. */}
        {(order ? order.processor_vat_rate !== undefined : can(PRODUCTION_ENTITY.price, 'read')) && (
          <PlainField label="Thuế suất nơi gia công" emptyText={processorName ? 'Máy lấy khi lưu' : 'Chưa chọn nơi gia công'}>
            {processorName && processorVat !== undefined && vatText(processorVat)}
          </PlainField>
        )}
      </FieldGroup>
    </>
  )
}

const vatText = (rate: string | null) => (Number(rate) > 0 ? `${formatQty(Number(rate) * 100)}%` : 'Không tính thuế')

/** Trang tạo chưa có đơn thì mọi ô đều ghi rõ là chưa có gì. */
function ProgressFacts({ order }: { order?: ProductionOrderDetail }) {
  const sum = (key: 'qty_received' | 'qty_ordered') => (order?.lines ?? []).reduce((total, line) => total + Number(line[key]), 0)
  const invoiced = Number(order?.qty_invoiced_not_received_total ?? 0)
  return (
    <>
      <PlainField label="Ngày đủ duyệt 7 bộ phận" emptyText="Chưa đủ duyệt">
        {formatDate(order?.approved_at)}
      </PlainField>
      <PlainField label="Ngày đủ NVL theo bộ phận" emptyText="Bộ phận chưa ghi đủ">
        {formatDate(order?.material_ready_all_date)}
      </PlainField>
      <PlainField label="Số ngày gửi đơn NCC" emptyText="Chưa gửi">
        {order?.delay_days != null && (
          <span className="flex flex-wrap items-center gap-2">
            {order.delay_days} ngày{!order.sent_date && ', chưa gửi'}
            <OrderWarningBadge warning={order.warning} />
          </span>
        )}
      </PlainField>
      <PlainField label="NCC nhập kho gần nhất" emptyText="Chưa nhập">
        {formatDate(order?.last_receipt_date)}
      </PlainField>
      <PlainField label="Nhận hàng về gần nhất" emptyText="Chưa nhận">
        {order?.last_return_date &&
          `${formatDate(order.last_return_date)}, đã nhận ${formatQty(sum('qty_received'))}/${formatQty(sum('qty_ordered'))}`}
      </PlainField>
      <PlainField label="Có hóa đơn chưa nhận về">
        <span className={cn(invoiced > 0 && 'text-destructive')}>{formatQty(invoiced)}</span>
      </PlainField>
    </>
  )
}

/** Nơi gia công của đơn so với nơi Kinh doanh đề xuất ở từng dòng yêu cầu; trống là không dòng nào có đề xuất. */
function processorCheck(lines: FactLine[], processorName: string): ReactNode {
  const wished = lines.filter((line) => line.request_code && line.wish_processor_name)
  if (wished.length === 0) return null
  if (!processorName) return <span className="font-normal text-muted-foreground">Chưa chọn nơi gia công</span>
  const different = unique(wished.filter((line) => line.wish_processor_name !== processorName).map((line) => line.product_code))
  if (different.length === 0) return 'Đúng nơi đề xuất'
  return <span className="text-destructive">Khác nơi đề xuất: {different.join(', ')}</span>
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
