import { ChevronRight, Plus, TriangleAlert, Wallet } from 'lucide-react'
import { Fragment, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { HelpHint } from '@/shared/ui/help-hint'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatUnitPrice } from '@/shared/utils/format-money'
import { isMock } from '../api/data-source'
import { useOrderPayables } from '../hooks/use-production-orders'
import type { OrderPayables, PayableEntry } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { PlainField } from './detail-fields'
import { CardEmpty, LazyCard } from './lazy-card'

const TITLE = 'Công nợ nơi gia công'
const EXPLAIN =
  'Mỗi phiếu nhập thành phẩm, mẫu, dư của dòng có đơn giá sinh một khoản phải trả bằng số nhập nhân đơn giá, cộng thuế theo nơi gia công. Ghi đơn giá sau thì máy tính lại cho các lần nhập đã có.'

const vnd = (value: string | number) => `${formatMoney(value)} đ`

/** Màu trạng thái yêu cầu thanh toán theo mã máy chủ (draft, submitted, approved, paid...); mã lạ là đang chờ. */
const REQUEST_TONE: Record<string, string> = {
  draft: TONE_CLASS.neutral,
  approved: TONE_CLASS.progress,
  paid: TONE_CLASS.done,
  rejected: TONE_CLASS.danger,
  cancelled: TONE_CLASS.neutral,
}

/**
 * Thẻ *Công nợ nơi gia công* (plan điều 64, hợp đồng 8.1): một số lớn, một thanh ba phần, một bảng. Chưa có khoản phải
 * trả, chưa có yêu cầu thanh toán và không có dòng nào đã nhập mà thiếu đơn giá thì không vẽ thẻ. Đơn giá ghi ở bảng sản
 * phẩm.
 */
export function OrderPayablesCard({ orderId, canSeePrice }: { orderId: number; canSeePrice: boolean }) {
  //  Người không có quyền xem tiền (chỉ có quyền lập yêu cầu thanh toán, plan 57 hướng A): không gọi /payables (máy chủ trả
  //  403), chỉ chỉ đường sang Tài chính.
  if (!canSeePrice) {
    return (
      <LazyCard title={TITLE} icon={Wallet}>
        {() => <CardEmpty>Lập yêu cầu thanh toán cho đơn này ở màn Yêu cầu thanh toán của phân hệ Tài chính.</CardEmpty>}
      </LazyCard>
    )
  }
  return <PricedCard orderId={orderId} />
}

function PricedCard({ orderId }: { orderId: number }) {
  const { data, isError, refetch } = useOrderPayables(orderId)
  if (isError && !data) {
    return (
      <LazyCard title={TITLE} icon={Wallet}>
        {() => (
          <p role="alert" className="text-sm text-destructive">
            Không tải được công nợ của đơn.{' '}
            <button type="button" className="underline" onClick={() => void refetch()}>
              Thử lại
            </button>
          </p>
        )}
      </LazyCard>
    )
  }
  if (!data?.has_content) return null
  return (
    <LazyCard
      title={TITLE}
      icon={Wallet}
      actions={
        <>
          <HelpHint label="Cách tính công nợ">{EXPLAIN}</HelpHint>
          <CreateRequestButton data={data} />
        </>
      }
    >
      {() => (
        <div className="space-y-4">
          {data.entries.length > 0 && <Summary data={data} />}
          {(data.warnings ?? []).map((warning) => (
            <Reminder key={warning.code}>{warning.message}</Reminder>
          ))}
          {data.unpriced_lines.map((line) => (
            <Reminder key={line.order_line_id}>
              {line.product_code} đã nhập {formatQty(line.qty)} {line.unit_name.toLowerCase()} nhưng chưa có đơn giá nên chưa tính nợ. Ghi đơn
              giá ở bảng sản phẩm.
            </Reminder>
          ))}
          {data.entries.length > 0 && <EntriesTable entries={data.entries} />}
        </div>
      )}
    </LazyCard>
  )
}

function Reminder({ children }: { children: React.ReactNode }) {
  return (
    <p
      role="status"
      className="flex items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200"
    >
      <TriangleAlert className="mt-0.5 size-4 shrink-0" aria-hidden />
      <span>{children}</span>
    </p>
  )
}

/** Số *Còn nợ* lớn, tổng phải trả và thuế; thanh ba phần không chồng nhau, cộng lại đúng tổng phải trả. */
function Summary({ data }: { data: OrderPayables }) {
  const total = Number(data.payable)
  const parts = [
    { label: 'Đã trả', value: data.split.paid, color: 'bg-emerald-600' },
    { label: 'Đang đề nghị', value: data.split.pending, color: 'bg-sky-600' },
    { label: 'Chưa đề nghị', value: data.split.unrequested, color: 'bg-muted-foreground/30' },
  ]
  return (
    <div className="space-y-3">
      <div>
        <p className="text-xs text-muted-foreground">Còn nợ nơi gia công</p>
        <p className="text-2xl leading-tight font-bold tabular-nums">{vnd(data.remaining)}</p>
        <p className="text-xs text-muted-foreground">
          trên tổng phải trả {vnd(data.payable)}
          {/*  Máy chủ trả tỉ lệ ('0.08'); màn ghi phần trăm. */}
          {Number(data.vat_rate) > 0 ? `, đã gồm thuế ${formatQty(Number(data.vat_rate) * 100)}%` : ', không tính thuế'}
        </p>
      </div>
      <div aria-hidden className="flex h-2.5 overflow-hidden rounded-full bg-muted">
        {total > 0 &&
          parts.map((part) => <div key={part.label} className={part.color} style={{ width: `${(Number(part.value) / total) * 100}%` }} />)}
      </div>
      <ul className="flex flex-wrap gap-x-5 gap-y-1 text-sm">
        {parts.map((part) => (
          <li key={part.label} className="flex items-center gap-1.5">
            <span aria-hidden className={cn('size-2.5 rounded-sm', part.color)} />
            <span className="text-muted-foreground">{part.label}</span> <b className="tabular-nums">{vnd(part.value)}</b>
          </li>
        ))}
      </ul>
    </div>
  )
}

function EntriesTable({ entries }: { entries: PayableEntry[] }) {
  const [openId, setOpenId] = useState<number | null>(null)
  return (
    <div className="overflow-x-auto rounded-md border">
      <table className="w-full min-w-160 text-sm">
        <thead className="bg-muted/50 text-left text-xs text-muted-foreground">
          <tr>
            <th className="px-3 py-2">Ngày nhập</th>
            <th className="px-3 py-2">Sản phẩm</th>
            <th className="px-3 py-2 text-right">Số nhập x đơn giá</th>
            <th className="px-3 py-2 text-right">Thành tiền</th>
            <th className="px-3 py-2">Thanh toán</th>
          </tr>
        </thead>
        <tbody>
          {entries.map((entry) => {
            const open = openId === entry.payable_id
            return (
              <Fragment key={entry.payable_id}>
                <tr
                  className={cn('cursor-pointer border-t align-top hover:bg-muted/40', entry.kept && 'bg-amber-50 dark:bg-amber-950/40')}
                  onClick={() => setOpenId(open ? null : entry.payable_id)}
                >
                  <td className="px-3 py-2">
                    <button type="button" className="flex items-center gap-1" aria-expanded={open} aria-label={`Chi tiết khoản ${entry.stock_doc_code}`}>
                      <ChevronRight className={cn('size-3.5 transition-transform', open && 'rotate-90')} aria-hidden />
                      {formatDate(entry.date)}
                    </button>
                    <p className="text-xs text-muted-foreground">
                      {entry.invoice_no ? `Hóa đơn ${entry.invoice_no}` : <span className="text-destructive">Chưa có số hóa đơn</span>}
                    </p>
                  </td>
                  <td className="px-3 py-2 font-semibold">{entry.product_code}</td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {formatQty(entry.qty)} x {entry.unit_price == null ? 'chưa có giá' : formatUnitPrice(entry.unit_price)}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    <b>{vnd(entry.total)}</b>
                    {entry.kept && <p className="text-xs font-medium text-amber-800 dark:text-amber-300">(giữ số)</p>}
                  </td>
                  <td className="px-3 py-2">
                    <PaymentState entry={entry} />
                  </td>
                </tr>
                {open && (
                  <tr className="border-t bg-muted/30">
                    <td colSpan={5} className="px-3 py-3">
                      <div className="grid grid-cols-2 gap-x-4 gap-y-2.5 lg:grid-cols-4">
                        <PlainField label="Phiếu nhập">
                          <StockDocCode entry={entry} />
                        </PlainField>
                        <PlainField label="Trước thuế">{vnd(entry.amount)}</PlainField>
                        <PlainField label="Thuế" emptyText="Không tính thuế">
                          {Number(entry.vat) > 0 && vnd(entry.vat)}
                        </PlainField>
                        <PlainField label="Người ghi lần nhập">{entry.receipt_creator_name}</PlainField>
                      </div>
                      {entry.kept && (
                        <p className="mt-2 text-xs text-muted-foreground">
                          Giữ số vì đã có đề nghị hoặc đã trả; theo lần nhập hiện tại trước thuế là {vnd(entry.expected_amount ?? '0')}.
                        </p>
                      )}
                    </td>
                  </tr>
                )}
              </Fragment>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

/** Số phiếu nhập; người xem được phiếu kho thì bấm mở phiếu, người khác chỉ thấy chữ. */
function StockDocCode({ entry }: { entry: PayableEntry }) {
  const { can } = usePermission()
  if (!entry.stock_doc_id || !can('stock_doc', 'read')) return entry.stock_doc_code || 'Chưa ghi sổ'
  return (
    <Link className="text-primary hover:underline" to={appRoutes.inventory.stockDocDetail(entry.stock_doc_id)}>
      {entry.stock_doc_code}
    </Link>
  )
}

/** Tình trạng thanh toán của một khoản: mọi yêu cầu chạm tới nó, và phần chưa ai đề nghị. */
function PaymentState({ entry }: { entry: PayableEntry }) {
  const { can } = usePermission()
  const canOpen = can('payment_request', 'read')
  const partial = entry.payment_requests.length > 0 && Number(entry.unrequested) > 0
  return (
    <ul className="space-y-1.5">
      {entry.payment_requests.map((request) => (
        <li key={request.id}>
          <Badge variant="outline" className={cn('border-transparent', REQUEST_TONE[request.status] ?? TONE_CLASS.pending)}>
            {request.status_label}
          </Badge>
          <p className="text-xs text-muted-foreground">
            {canOpen ? (
              <Link
                className="text-primary hover:underline"
                to={appRoutes.finance.paymentRequestDetail(request.id)}
                onClick={(event) => event.stopPropagation()}
              >
                {request.code}
              </Link>
            ) : (
              request.code
            )}
            {request.creator_name && `, ${request.creator_name} lập`}
          </p>
        </li>
      ))}
      {(entry.payment_requests.length === 0 || partial) && (
        <li>
          <Badge variant="outline" className={cn('border-transparent', TONE_CLASS.neutral)}>
            Chưa đề nghị{partial && ` ${vnd(entry.unrequested)}`}
          </Badge>
        </li>
      )}
    </ul>
  )
}

/**
 * Nút *Tạo yêu cầu thanh toán*: mở trang tạo của Tài chính điền sẵn các khoản chưa đề nghị (như màn Công nợ phải trả);
 * duyệt và chi làm ở đó (plan mục 10). Điều kiện và quyền do máy chủ tính (plan 51, 52).
 */
function CreateRequestButton({ data }: { data: OrderPayables }) {
  const navigate = useNavigate()
  const open = data.entries.filter((entry) => entry.not_requested)
  if (!data.can_create_payment_request || data.entries.length === 0) return null
  const create = () => {
    if (isMock('payable')) {
      toast.info('Tạo yêu cầu thanh toán chạy được khi thẻ Công nợ đã nối máy chủ.')
      return
    }
    navigate(`${appRoutes.finance.paymentRequestNew}?payables=${open.map((entry) => entry.payable_id).join(',')}`)
  }
  return (
    <span title={open.length === 0 ? 'Mọi khoản đã có yêu cầu thanh toán' : undefined}>
      <Button type="button" size="sm" disabled={open.length === 0} onClick={create}>
        <Plus className="size-4" />
        Tạo yêu cầu thanh toán
      </Button>
    </span>
  )
}
