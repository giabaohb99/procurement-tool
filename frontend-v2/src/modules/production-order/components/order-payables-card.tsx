import { Plus, Wallet } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatUnitPrice } from '@/shared/utils/format-money'
import { isMock } from '../api/data-source'
import { useOrderPayables, usePatchLinePrice } from '../hooks/use-production-orders'
import type { OrderPayables, PayableLine } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { CardBodySkeleton, CardEmpty, LazyCard } from './lazy-card'

interface OrderPayablesCardProps {
  orderId: number
  /** Có `production_price.read`. Không có (người chỉ có quyền lập yêu cầu thanh toán, plan 52) thì ẩn mọi ô đơn giá. */
  canSeePrice: boolean
  /** Máy chủ cho sửa đơn giá, thuế suất (`actions.can_edit_price`, quyền production_price.write). */
  canEditPrice: boolean
}

const vnd = (value: string | number) => `${formatMoney(value)} đ`

/** Màu trạng thái yêu cầu thanh toán theo mã máy chủ (draft, submitted, approved, paid...); mã lạ là đang chờ. */
const REQUEST_TONE: Record<string, string> = {
  draft: TONE_CLASS.neutral,
  approved: TONE_CLASS.progress,
  paid: TONE_CLASS.done,
  rejected: TONE_CLASS.danger,
  cancelled: TONE_CLASS.danger,
}

/**
 * Thẻ 6 *Công nợ nơi gia công* của chi tiết đơn (bản mẫu 1.1, hợp đồng 8.1, plan điều 25, 49). Chỉ vẽ cho người có
 * `production_price.read` (trang gác). Bốn ô số, dải giải thích, ô đơn giá từng dòng (lưu khi rời ô), thuế suất của nơi
 * gia công chỉ xem (plan điều 49 bản 4626ed3e9), bảng
 * khoản phải trả theo phiếu nhập có dòng Tổng, bảng yêu cầu thanh toán cùng nút *Tạo yêu cầu thanh toán* mở phiếu của
 * phần Tài chính điền sẵn các khoản còn chưa đề nghị (duyệt và chi vẫn ở Tài chính).
 */
export function OrderPayablesCard({ orderId, canSeePrice, canEditPrice }: OrderPayablesCardProps) {
  //  Người không có quyền xem tiền (chỉ có quyền lập yêu cầu thanh toán, plan 57 hướng A): không gọi /payables (máy chủ trả
  //  403), chỉ chỉ đường sang Tài chính.
  if (!canSeePrice) {
    return (
      <LazyCard title="Công nợ nơi gia công" icon={Wallet}>
        {() => <CardEmpty>Lập yêu cầu thanh toán cho đơn này ở màn Yêu cầu thanh toán của phân hệ Tài chính.</CardEmpty>}
      </LazyCard>
    )
  }
  return (
    <LazyCard title="Công nợ nơi gia công" icon={Wallet} actions={<RemainingBadge orderId={orderId} />}>
      {() => <PayablesBody orderId={orderId} canSeePrice={canSeePrice} canEditPrice={canEditPrice} />}
    </LazyCard>
  )
}

function RemainingBadge({ orderId }: { orderId: number }) {
  const { data } = useOrderPayables(orderId)
  if (!data) return null
  const remaining = Number(data.remaining)
  return (
    <Badge variant="outline" className={cn('border-transparent font-medium', remaining > 0 ? TONE_CLASS.pending : TONE_CLASS.neutral)}>
      {Number(data.payable) > 0 ? `Còn nợ ${vnd(remaining)}` : 'Chưa có'}
    </Badge>
  )
}

function PayablesBody({ orderId, canSeePrice, canEditPrice }: OrderPayablesCardProps) {
  const { data, isLoading } = useOrderPayables(orderId)
  if (isLoading) return <CardBodySkeleton rows={4} />
  if (!data) return <CardEmpty>Không tải được công nợ của đơn.</CardEmpty>
  return (
    <div className="space-y-4">
      {(data.warnings ?? []).map((warning) => (
        <p
          key={warning.code}
          role="status"
          className="rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:bg-amber-950 dark:text-amber-200"
        >
          {warning.message}
        </p>
      ))}
      <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
        <Tile label="Phải trả nơi gia công" value={vnd(data.payable)} />
        <Tile label="Đã đề nghị thanh toán" value={vnd(data.requested)} />
        <Tile label="Đã trả" value={vnd(data.paid)} />
        <Tile label="Còn nợ" value={vnd(data.remaining)} strong={Number(data.remaining) > 0} />
      </div>
      <p className="rounded-md border border-sky-200 bg-sky-50 px-3 py-2 text-sm text-sky-900 dark:border-sky-900 dark:bg-sky-950/40 dark:text-sky-200">
        Dòng nào có đơn giá gia công thì mỗi phiếu nhập thành phẩm, mẫu, dư sinh một khoản phải trả bằng số nhập nhân đơn
        giá, cộng thuế theo thuế suất của nơi gia công. Không có đơn giá thì chưa sinh gì; ghi đơn giá sau thì máy tính lại
        cho các lần nhập đã có.
      </p>
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
        {canSeePrice &&
          data.lines.map((line) => (
            <LinePrice key={line.order_line_id} orderId={orderId} line={line} editable={canEditPrice} />
          ))}
        <div className="min-w-0">
          <Label className="mb-1.5">Thuế suất của nơi gia công</Label>
          <ReadOnlyValue>
            {/*  Máy chủ trả tỉ lệ ('0.08'); màn ghi phần trăm. */}
            {!Number(data.vat_rate) ? (
              <span className="text-muted-foreground">Không tính thuế</span>
            ) : (
              `${formatQty(Number(data.vat_rate) * 100)}%`
            )}
          </ReadOnlyValue>
        </div>
      </div>
      <EntriesTable data={data} showPrice={canSeePrice} />
      <RequestsTable data={data} />
    </div>
  )
}

function Tile({ label, value, strong }: { label: string; value: string; strong?: boolean }) {
  return (
    <div className="rounded-md border bg-card px-3 py-2">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className={cn('text-lg font-bold tabular-nums', strong && 'text-red-700 dark:text-red-400')}>{value}</p>
    </div>
  )
}

/** Chuỗi số người gõ (dấu chấm ngăn nghìn, dấu phẩy thập phân kiểu Việt) đổi về chuỗi máy chủ nhận; trống là null. */
function toDecimal(text: string): string | null {
  const cleaned = text.trim().replace(/\./g, '').replace(',', '.')
  if (cleaned === '') return null
  return Number.isFinite(Number(cleaned)) ? cleaned : 'NaN'
}

function LinePrice({ orderId, line, editable }: { orderId: number; line: PayableLine; editable: boolean }) {
  const patch = usePatchLinePrice(orderId)
  const shown = line.unit_price == null ? '' : formatUnitPrice(line.unit_price)
  const [price, setPrice] = useState(shown)
  const [error, setError] = useState('')

  const save = () => {
    const unit_price = toDecimal(price)
    if (unit_price === 'NaN') return setError('Gõ số, ví dụ 1.250')
    if (unit_price === toDecimal(shown)) return
    setError('')
    patch.mutate(
      { lineId: line.order_line_id, unit_price },
      {
        onSuccess: () => setPrice(unit_price ? formatUnitPrice(unit_price) : ''),
        onError: () => setError('Chưa lưu được, số vẫn giữ trong ô'),
      },
    )
  }

  const label = `Đơn giá gia công ${line.product_code} (đ, không bắt buộc)`
  if (!editable) {
    return (
      <div className="min-w-0">
        <Label className="mb-1.5">{label}</Label>
        <ReadOnlyValue>{shown || <span className="text-muted-foreground">(chưa có)</span>}</ReadOnlyValue>
      </div>
    )
  }
  return (
    <div className="min-w-0">
      <Label className="mb-1.5" htmlFor={`price-${line.order_line_id}`}>
        {label}
      </Label>
      <Input
        id={`price-${line.order_line_id}`}
        inputMode="decimal"
        value={price}
        aria-invalid={Boolean(error)}
        className={cn('tabular-nums', error && 'border-destructive')}
        onChange={(event) => setPrice(event.target.value)}
        onBlur={save}
        onKeyDown={(event) => {
          //  Enter cũng lưu (Agent 4 soát dev 28/12): rời ô là đường lưu duy nhất, nên Enter chỉ cần bỏ trỏ khỏi ô; không để
          //  Enter gửi biểu mẫu cha.
          if (event.key === 'Enter') {
            event.preventDefault()
            event.currentTarget.blur()
          }
        }}
      />
      {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
    </div>
  )
}

function EntriesTable({ data, showPrice }: { data: OrderPayables; showPrice: boolean }) {
  const columns = showPrice ? 8 : 7
  return (
    <section className="space-y-2">
      <h3 className="text-sm font-semibold">Khoản phải trả theo phiếu nhập</h3>
      <div className="overflow-x-auto rounded-md border">
        <table className="w-full text-sm">
          <thead className="bg-muted/50 text-left text-xs text-muted-foreground">
            <tr>
              <th className="px-3 py-2">Ngày</th>
              <th className="px-3 py-2">Phiếu nhập</th>
              <th className="px-3 py-2">Mã hàng</th>
              <th className="px-3 py-2 text-right">Số nhập</th>
              {showPrice && <th className="px-3 py-2 text-right">Đơn giá</th>}
              <th className="px-3 py-2 text-right">Trước thuế</th>
              <th className="px-3 py-2 text-right">Thuế</th>
              <th className="px-3 py-2 text-right">Thành tiền</th>
            </tr>
          </thead>
          <tbody>
            {data.entries.length === 0 ? (
              <tr>
                <td colSpan={columns} className="px-3 py-3 text-center text-muted-foreground">
                  Chưa có khoản phải trả: cần lần nhập đã vào sổ và dòng có đơn giá.
                </td>
              </tr>
            ) : (
              data.entries.map((entry) => (
                <tr
                  key={entry.payable_id}
                  className={cn('border-t', entry.kept && 'bg-amber-50 dark:bg-amber-950/40')}
                  title={
                    entry.kept
                      ? `Giữ số vì đã có đề nghị hoặc đã trả; theo lần nhập hiện tại trước thuế là ${formatMoney(entry.expected_amount ?? '0')}`
                      : undefined
                  }
                >
                  <td className="px-3 py-2">
                    {formatDate(entry.date)}
                    {entry.kept && <span className="ml-1 text-xs font-medium text-amber-800 dark:text-amber-300">(giữ số)</span>}
                  </td>
                  <td className="px-3 py-2">{entry.stock_doc_code}</td>
                  <td className="px-3 py-2">{entry.product_code}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatQty(entry.qty)}</td>
                  {showPrice && (
                    <td className="px-3 py-2 text-right tabular-nums">
                      {entry.unit_price == null ? <span>—</span> : formatUnitPrice(entry.unit_price)}
                    </td>
                  )}
                  <td className="px-3 py-2 text-right tabular-nums">{formatMoney(entry.amount)}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{Number(entry.vat) ? formatMoney(entry.vat) : <span>—</span>}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatMoney(entry.total)}</td>
                </tr>
              ))
            )}
          </tbody>
          {data.entries.length > 0 && (
            <tfoot>
              <tr className="border-t font-semibold">
                <td colSpan={columns - 1} className="px-3 py-2">
                  Tổng
                </td>
                <td className="px-3 py-2 text-right tabular-nums">{vnd(data.entries_total)}</td>
              </tr>
            </tfoot>
          )}
        </table>
      </div>
    </section>
  )
}

function RequestsTable({ data }: { data: OrderPayables }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  //  Máy chủ mới trả cờ riêng (quyền + phạm vi công nợ phủ đơn, plan 51, 52); máy chủ cũ thì đoán theo quyền.
  const canCreate = data.can_create_payment_request ?? can('payment_request', 'create')
  const canOpen = can('payment_request', 'read')
  const open = data.entries.filter((entry) => entry.not_requested === true)

  //  Trang tạo của Tài chính nhận `?payables=` (như màn Công nợ phải trả); duyệt và chi làm ở đó (plan mục 10).
  const createRequest = () => {
    if (isMock('payable')) {
      toast.info('Tạo yêu cầu thanh toán chạy được khi thẻ Công nợ đã nối máy chủ.')
      return
    }
    navigate(`${appRoutes.finance.paymentRequestNew}?payables=${open.map((entry) => entry.payable_id).join(',')}`)
  }

  return (
    <section className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold">Yêu cầu thanh toán ({data.payment_requests.length} phiếu)</h3>
        {canCreate && (
          <Button
            type="button"
            size="sm"
            variant="outline"
            disabled={open.length === 0}
            title={open.length === 0 ? 'Mọi khoản phải trả đã có yêu cầu thanh toán' : undefined}
            onClick={createRequest}
          >
            <Plus className="size-4" />
            Tạo yêu cầu thanh toán
          </Button>
        )}
      </div>
      <div className="overflow-x-auto rounded-md border">
        <table className="w-full text-sm">
          <thead className="bg-muted/50 text-left text-xs text-muted-foreground">
            <tr>
              <th className="px-3 py-2">Số phiếu</th>
              <th className="px-3 py-2">Ngày</th>
              <th className="px-3 py-2 text-right">Số tiền</th>
              <th className="px-3 py-2">Trạng thái</th>
              <th className="px-3 py-2">Người lập</th>
              <th className="px-3 py-2">Nội dung</th>
            </tr>
          </thead>
          <tbody>
            {data.payment_requests.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-3 py-3 text-center text-muted-foreground">
                  Chưa có yêu cầu thanh toán nào.
                </td>
              </tr>
            ) : (
              data.payment_requests.map((request) => (
                <tr key={request.id} className="border-t">
                  <td className="px-3 py-2">
                    {canOpen ? (
                      <Link className="text-primary hover:underline" to={appRoutes.finance.paymentRequestDetail(request.id)}>
                        {request.code}
                      </Link>
                    ) : (
                      request.code
                    )}
                  </td>
                  <td className="px-3 py-2">{formatDate(request.date)}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{vnd(request.amount)}</td>
                  <td className="px-3 py-2">
                    <Badge variant="outline" className={cn('border-transparent', REQUEST_TONE[request.status] ?? TONE_CLASS.pending)}>
                      {request.status_label}
                    </Badge>
                  </td>
                  <td className="px-3 py-2">{request.creator_name}</td>
                  <td className="px-3 py-2">{request.note}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  )
}
