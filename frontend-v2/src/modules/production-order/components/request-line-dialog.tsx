import { useId, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { SpecialItemsField, SpecialItemsView } from '../additions/special-items-card'
import { SPECIAL_FIELDS } from '../additions/special-items'
import {
  REQUEST_KIND_OPTIONS,
  requestKindLabel,
} from '../config/request-line-fields'
import { useRequestBomLookup, useRequestOrders } from '../hooks/use-production-requests'
import type {
  ProductionRequestLine,
  RequestLineOrder,
  RequestOption,
} from '../types/production-request'
import {
  boxText,
  cartonRemainderText,
  expectedCountText,
  leadDays,
  setBottleQty,
  setCartonQty,
  setPackSize,
  type RequestLineDraft,
} from '../utils/request-line-draft'
import { DateCellInput } from './date-cell-input'
import { BomField } from './order-line-figures'
import { FieldGroup, PlainField } from './detail-fields'
import { MilestoneTimeline } from './milestone-timeline'
import { ProgressBar } from './progress-bars'

/** Số của dòng đã lưu mà popup chỉ xem cần: tiến độ, ngày đồng bộ từ đơn, chữ đồng bộ từ đơn. */
export type RequestLineFacts = Pick<
  ProductionRequestLine,
  | 'id'
  | 'qty_ordered'
  | 'qty_produced'
  | 'qty_received'
  | 'qty_remaining'
  | 'qty_skipped'
  | 'label_approval_text'
  | 'packaging_survey_text'
  | 'label_plan_text'
  | 'semi_plan_text'
  | 'sent_date'
  | 'material_ready_date'
  | 'expected_date'
  | 'last_received_date'
  | 'order_count'
  | 'expected_date_count'
  | 'orders'
>

interface RequestLineDialogProps {
  /** `null` là hộp đang đóng. */
  line: RequestLineDraft | null
  lineNumber: number
  requestDate: string
  onClose: () => void
  /** Có thì hộp ở chế độ sửa: *Ghi vào dòng* chỉ sửa bản đang gõ trên trang, chưa gọi máy chủ. */
  onApply?: (line: RequestLineDraft) => void
  /** Danh sách nơi gia công cho ô *NCC đề xuất*; chỉ cần ở chế độ sửa. */
  processors?: RequestOption[]
  /**
   * Số của dòng đã lưu, đồng bộ từ đơn hàng; dòng mới gõ và trang tạo thì không có. `approved` là yêu cầu đã duyệt.
   */
  saved?: { requestId: number; approved: boolean; facts: RequestLineFacts }
  /** Vì sao đang khóa và làm gì để sửa; đúng câu của dải khóa đầu trang (`requestLockText`). Trống thì không hiện. */
  lockText?: string
}

/**
 * Popup dòng của Yêu cầu sản xuất (M4; plan điều 60, 62, 68, 74; mẫu `rLine`, `rfPop` bản 2.7). Mọi trạng thái, kể cả trang
 * tạo, có cùng bộ trường: Thời gian, Tiến độ, Số lượng và ngày, Thông tin thêm, Từ danh mục sản phẩm; chưa lên đơn thì số là
 * 0, ngày ghi *Chưa lên đơn*. Riêng *Theo từng đơn* chỉ hiện khi dòng lên từ hai đơn. Lúc sửa thì ô nhập đứng trước, số
 * đồng bộ từ đơn đứng sau. Ô lấy từ danh mục là chữ thường.
 */
export function RequestLineDialog({
  line,
  lineNumber,
  requestDate,
  onClose,
  onApply,
  processors = [],
  saved,
  lockText,
}: RequestLineDialogProps) {
  const [draft, setDraft] = useState(line)
  const [dateInvalid, setDateInvalid] = useState(false)
  //  Giữ dòng cuối cùng trong lúc hộp chạy hiệu ứng đóng, kẻo thân hộp trống một nhịp.
  //  Đang sửa thì chỉ chép lại khi sang dòng khác: trang tự tải lại giữa chừng không được đè chữ đang gõ.
  if (useHasChanged(onApply ? (line && (line.id ?? line.key)) : line) && line) {
    setDraft(line)
    setDateInvalid(false)
  }

  if (!draft) return null

  const editable = Boolean(onApply)
  const unit = draft.unit_name.toLowerCase() || 'chai, gói'

  return (
    <Dialog open={line !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        className="flex max-h-[92dvh] flex-col overflow-hidden sm:max-w-4xl"
        //  Ô gõ được đầu tiên là ô số thùng: để hộp tự đặt con trỏ vào đó thì lỡ phím là đè mất số.
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus({ preventScroll: true })
        }}
      >
        <DialogHeader className="shrink-0 pr-8 text-left">
          <DialogTitle>
            Dòng {lineNumber}: {draft.product_code || 'chưa chọn mã hàng'}
            {draft.product_code && `, ${formatQuantity(draft.qty)} ${unit}`}
          </DialogTitle>
          <DialogDescription className="sr-only">
            Chi tiết dòng {lineNumber} của yêu cầu sản xuất
          </DialogDescription>
        </DialogHeader>

        <div className="-mx-6 min-h-0 flex-1 space-y-4 overflow-y-auto px-6 pb-1">
          {editable ? (
            <EditBody
              draft={draft}
              unit={unit}
              processors={processors}
              dateInvalid={dateInvalid}
              onDraft={setDraft}
              onDateInvalid={setDateInvalid}
              requestDate={requestDate}
              saved={saved}
            />
          ) : (
            <ReadBody draft={draft} unit={unit} requestDate={requestDate} saved={saved} lockText={lockText} />
          )}
          <FieldGroup title="Từ danh mục sản phẩm">
            <PlainField label="Mã hàng">{draft.product_code}</PlainField>
            <PlainField label="Tên hàng">{draft.product_name}</PlainField>
            <PlainField label="Tên pháp lý">{draft.legal_name}</PlainField>
            <PlainField label="Phân loại">{draft.category_name}</PlainField>
            <PlainField label="Đơn vị tính">{draft.unit_name}</PlainField>
          </FieldGroup>
        </div>

        <DialogFooter className="shrink-0">
          <Button type="button" variant="outline" onClick={onClose}>
            Đóng
          </Button>
          {onApply && (
            <Button
              type="button"
              disabled={dateInvalid}
              onClick={() => {
                onApply(draft)
                onClose()
              }}
            >
              Ghi vào dòng
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

const PRICE_LABEL = 'Giá bán thấp nhất theo CSBH (chỉ ghi nhận)'

/** Popup chỉ xem (mẫu `rLine`). */
function ReadBody({
  draft,
  unit,
  requestDate,
  saved,
  lockText,
}: {
  draft: RequestLineDraft
  unit: string
  requestDate: string
  saved?: RequestLineDialogProps['saved']
  lockText?: string
}) {
  return (
    <>
      <SyncGroups draft={draft} unit={unit} saved={saved} />
      <FieldGroup title="Số lượng và ngày" className="lg:grid-cols-3">
        <PlainField label="Thùng">{draft.pack_size > 0 && formatQuantity(draft.qty_carton)}</PlainField>
        <PlainField label={`Quy cách (${unit} một thùng)`} emptyText="Chưa có quy cách">
          {draft.pack_size > 0 && draft.pack_size}
        </PlainField>
        <PlainField label={draft.unit_name || 'Chai, gói'}>
          {formatQuantity(draft.qty)}
          {draft.pack_size > 0 && (
            <span className="ml-2 text-xs font-normal text-muted-foreground">{boxText(draft.qty, draft.pack_size)}</span>
          )}
        </PlainField>
        <PlainField label="Ngày yêu cầu sẵn kho">{draft.need_date && formatDate(draft.need_date)}</PlainField>
        <PlainField label="NCC đề xuất">{draft.wish_processor_name}</PlainField>
        <BomField line={{ kind: 'request', id: draft.id, key: draft.key, productId: draft.product_id }} readOnly label="Định mức trong chi tiết" />
        <LeadDays requestDate={requestDate} needDate={draft.need_date} />
      </FieldGroup>

      <FieldGroup title="Thông tin thêm">
        <PlainField label="Loại yêu cầu">{requestKindLabel(draft.request_kind)}</PlainField>
        <PlainField label="Mã BDM BTP">{draft.bdm_btp_code}</PlainField>
        <PlainField label={PRICE_LABEL}>
          {draft.min_sale_price > 0 && formatUnitPrice(draft.min_sale_price)}
        </PlainField>
        <PlainField label="Yêu cầu khác" full multiline>
          {draft.note}
        </PlainField>
        {lockText && <GroupNote>{lockText}</GroupNote>}
      </FieldGroup>
      {SPECIAL_FIELDS.map(({ key, label, hint }) => (
        <FieldGroup key={key} title={hint ? `${label} (${hint})` : label} className="sm:grid-cols-1">
          <div className="text-sm">
            <SpecialItemsView value={draft[key]} />
          </div>
        </FieldGroup>
      ))}
    </>
  )
}

function LeadDays({ requestDate, needDate }: { requestDate: string; needDate: string }) {
  const days = leadDays(requestDate, needDate)
  return (
    <PlainField label="Số ngày sản xuất" emptyText="Chưa có">
      {days !== null && `${days} ngày`}
    </PlainField>
  )
}

const NOT_ORDERED = 'Chưa lên đơn'

/**
 * Hai nhóm *Thời gian*, *Tiến độ* đồng bộ từ đơn hàng, chỉ xem, có ở mọi trạng thái (plan điều 74). Ngày và ba thanh tính
 * trên số đang có trong hộp nên lúc sửa thì đổi theo chữ đang gõ.
 */
function SyncGroups({
  draft,
  unit,
  saved,
}: {
  draft: RequestLineDraft
  unit: string
  saved?: RequestLineDialogProps['saved']
}) {
  const facts = saved?.facts
  const ordered = Number(facts?.qty_ordered) > 0 || (facts?.order_count ?? 0) > 0
  const emptyText = ordered ? undefined : NOT_ORDERED
  const amount = (value: string | number | undefined) => `${formatQuantity(Number(value) || 0)} ${unit}`
  return (
    <>
      <MilestoneTimeline
        items={[
          { key: 'sent', label: 'Gửi NCC', date: facts?.sent_date, kind: 'done', emptyText },
          { key: 'material', label: 'NCC đủ NVL', date: facts?.material_ready_date, kind: 'done', emptyText },
          {
            key: 'received',
            label: 'Nhận gần nhất',
            date: facts?.last_received_date,
            kind: 'done',
            emptyText,
            note: facts?.last_received_date
              ? `${formatQuantity(facts.qty_received)}/${formatQuantity(draft.qty)} ${unit}`
              : undefined,
          },
          {
            key: 'expected',
            label: 'Dự kiến có hàng',
            date: facts?.expected_date,
            kind: 'plan',
            emptyText,
            note: facts?.expected_date ? expectedCountText(facts) || undefined : undefined,
          },
          { key: 'need', label: 'Yêu cầu sẵn kho', date: draft.need_date, kind: 'target' },
        ]}
      />
      <FieldGroup title="Tiến độ" className="sm:grid-cols-1">
        <ProgressBar label="Đã lên đơn" value={facts?.qty_ordered ?? 0} max={draft.qty} />
        <ProgressBar label="NCC đã làm" value={facts?.qty_produced ?? 0} max={draft.qty} />
        <ProgressBar label="Đã nhận về" value={facts?.qty_received ?? 0} max={draft.qty} />
        <div className="mt-2 grid gap-x-4 gap-y-3 sm:grid-cols-2">
          {/*  Bốn ô ghi trên dòng đơn hàng, đồng bộ về (plan điều 59, L05): chỉ chữ. */}
          <PlainField label="NCC duyệt nhãn" emptyText={NOT_ORDERED}>
            {facts?.label_approval_text}
          </PlainField>
          <PlainField label="Khảo sát VTBB" emptyText={NOT_ORDERED}>
            {facts?.packaging_survey_text}
          </PlainField>
          {/*  Chưa duyệt thì chưa dòng nào chờ lên đơn, số máy chủ trả lúc này chỉ là số yêu cầu. */}
          <PlainField label="Còn chờ lên đơn" emptyText="Chưa duyệt">
            {saved?.approved && amount(facts?.qty_remaining)}
          </PlainField>
          <PlainField label="Đã bỏ, không lên đơn">{amount(facts?.qty_skipped)}</PlainField>
          <PlainField label="Đã dự trù nhãn" emptyText={emptyText}>
            {facts?.label_plan_text}
          </PlainField>
          <PlainField label="Đã dự trù BTP" emptyText={emptyText}>
            {facts?.semi_plan_text}
          </PlainField>
        </div>
      </FieldGroup>
      {saved &&
        facts &&
        (facts.order_count ?? 0) > 1 &&
        (facts.orders ? (
          <PerOrderGroup rows={facts.orders} />
        ) : (
          <PerOrderFetched requestId={saved.requestId} lineId={facts.id} />
        ))}
    </>
  )
}

/** Máy chủ cũ chưa trả `orders[]` trên dòng: đọc lại thẻ đơn liên kết, lọc theo dòng. */
function PerOrderFetched({ requestId, lineId }: { requestId: number; lineId: number }) {
  const { data } = useRequestOrders(requestId)
  return (
    <PerOrderGroup rows={(data?.items ?? []).filter((item) => item.request_line_id === lineId)} />
  )
}

/** Nhóm *Theo từng đơn* (plan điều 62): chỉ khi dòng lên từ hai đơn trở lên. */
function PerOrderGroup({ rows }: { rows: RequestLineOrder[] }) {
  if (rows.length === 0) return null
  return (
    <section aria-label="Theo từng đơn" className="space-y-2">
      <h3 className="border-b pb-1 text-sm font-semibold">Theo từng đơn</h3>
      <div className="overflow-x-auto rounded-lg border">
        <table className="w-full text-sm">
          <thead className="bg-row-head text-left">
            <tr>
              <th className="px-3 py-1.5 font-medium">Đơn hàng</th>
              <th className="px-3 py-1.5 font-medium">Nơi gia công</th>
              <th className="px-3 py-1.5 text-right font-medium">Số đặt</th>
              <th className="px-3 py-1.5 font-medium">Dự kiến có hàng</th>
              <th className="px-3 py-1.5 text-right font-medium">NCC đã làm</th>
              <th className="px-3 py-1.5 text-right font-medium">Đã nhận về</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={`${row.order_code}-${index}`} className="border-t">
                <td className="px-3 py-1.5">
                  {row.order_id ? (
                    <Link
                      className="font-medium text-primary hover:underline"
                      to={appRoutes.production.orderDetail(row.order_id)}
                    >
                      {row.order_code}
                    </Link>
                  ) : (
                    <span className="font-medium">{row.order_code}</span>
                  )}
                </td>
                <td className="px-3 py-1.5">{row.processor_name}</td>
                <td className="px-3 py-1.5 text-right tabular-nums">
                  {formatQuantity(row.qty_ordered)}
                </td>
                <td className="px-3 py-1.5">
                  {row.expected_date ? (
                    formatDate(row.expected_date)
                  ) : (
                    <span className="text-muted-foreground">Chưa có ngày</span>
                  )}
                </td>
                <td className="px-3 py-1.5 text-right tabular-nums">
                  {formatQuantity(row.qty_produced)}
                </td>
                <td className="px-3 py-1.5 text-right tabular-nums">
                  {formatQuantity(row.qty_received)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

/** Popup sửa ở trang tạo và phiếu nháp (mẫu `rfPop`). */
function EditBody({
  draft,
  unit,
  processors,
  dateInvalid,
  onDraft,
  onDateInvalid,
  requestDate,
  saved,
}: {
  draft: RequestLineDraft
  unit: string
  processors: RequestOption[]
  dateInvalid: boolean
  onDraft: (line: RequestLineDraft) => void
  onDateInvalid: (invalid: boolean) => void
  requestDate: string
  saved?: RequestLineDialogProps['saved']
}) {
  const remainder = cartonRemainderText(draft)
  const patch = (values: Partial<RequestLineDraft>) => onDraft({ ...draft, ...values })
  return (
    <>
      <FieldGroup title="Số lượng và ngày" className="lg:grid-cols-3">
        <EditField id="request-line-qty-carton" label="Thùng">
          <NumberInput
            id="request-line-qty-carton"
            value={draft.qty_carton}
            maxDecimals={3}
            onChange={(value) => onDraft(setCartonQty(draft, value))}
          />
        </EditField>
        <EditField id="request-line-pack-size" label={`Quy cách (${unit} một thùng)`}>
          <NumberInput
            id="request-line-pack-size"
            value={draft.pack_size}
            decimals={false}
            onChange={(value) => onDraft(setPackSize(draft, value))}
          />
        </EditField>
        <EditField id="request-line-qty" label={draft.unit_name || 'Chai, gói'}>
          <NumberInput
            id="request-line-qty"
            value={draft.qty}
            maxDecimals={3}
            onChange={(value) => onDraft(setBottleQty(draft, value))}
          />
          {draft.pack_size <= 0 ? (
            <p className="text-xs text-destructive">Chưa có quy cách</p>
          ) : (
            remainder && <p className="text-xs text-muted-foreground">{remainder}</p>
          )}
        </EditField>
        <EditField id="request-line-need-date" label="Ngày yêu cầu sẵn kho">
          <DateCellInput
            id="request-line-need-date"
            value={draft.need_date}
            onChange={(value) => patch({ need_date: value })}
            onInvalidChange={onDateInvalid}
          />
          {dateInvalid && <p className="text-xs text-destructive">Ngày không hợp lệ</p>}
        </EditField>
        <BomField line={{ kind: 'request', id: draft.id, key: draft.key, productId: draft.product_id }} readOnly={false} label="Định mức trong chi tiết" />
        <EditField id="request-line-processor" label="NCC đề xuất">
          <SearchSelect
            clearable
            value={draft.wish_processor_id ? String(draft.wish_processor_id) : ''}
            options={processors.map((processor) => ({
              value: String(processor.id),
              label: processor.name,
              hint: processor.code,
            }))}
            placeholder="Chọn nơi gia công"
            ariaLabel="NCC đề xuất"
            className="w-full"
            onChange={(value) =>
              patch({
                wish_processor_id: value ? Number(value) : null,
                wish_processor_name:
                  processors.find((processor) => String(processor.id) === value)?.name ?? '',
              })
            }
          />
        </EditField>
        <LeadDays requestDate={requestDate} needDate={draft.need_date} />
      </FieldGroup>

      <FieldGroup title="Thông tin thêm" className="lg:grid-cols-3">
        <EditField id="request-line-kind" label="Loại yêu cầu">
          <Select
            value={String(draft.request_kind)}
            onValueChange={(next) => patch({ request_kind: Number(next) })}
          >
            <SelectTrigger id="request-line-kind" className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {REQUEST_KIND_OPTIONS.map((option) => (
                <SelectItem key={option.value} value={String(option.value)}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </EditField>
        <BomCodeField
          value={draft.bdm_btp_code}
          productId={draft.product_id}
          onChange={(bdm_btp_code) => patch({ bdm_btp_code })}
        />
        <EditField id="request-line-price" label={PRICE_LABEL}>
          <NumberInput
            id="request-line-price"
            value={draft.min_sale_price}
            maxDecimals={4}
            onChange={(value) => patch({ min_sale_price: value })}
          />
        </EditField>
        <EditField id="request-line-note" label="Yêu cầu khác" full>
          <Textarea
            id="request-line-note"
            rows={2}
            value={draft.note}
            maxLength={500}
            onChange={(event) => patch({ note: event.target.value })}
          />
        </EditField>
      </FieldGroup>
      {SPECIAL_FIELDS.map(({ key, label, hint }) => (
        <FieldGroup key={key} title={`${hint ? `${label} (${hint})` : label} *`} className="sm:grid-cols-1">
          <SpecialItemsField label={label} value={draft[key]} onChange={(value) => patch({ [key]: value })} />
        </FieldGroup>
      ))}
      <SyncGroups draft={draft} unit={unit} saved={saved} />
    </>
  )
}

function EditField({
  id,
  label,
  full,
  children,
}: {
  id: string
  label: string
  full?: boolean
  children: ReactNode
}) {
  return (
    <div className={cn('min-w-0 space-y-1.5', full && 'col-span-full')}>
      <Label htmlFor={id}>{label}</Label>
      {children}
    </div>
  )
}

/** Câu nhỏ cuối nhóm, nói vì sao các ô của nhóm không sửa được ở đây. */
function GroupNote({ children }: { children: ReactNode }) {
  return <p className="col-span-full text-xs text-muted-foreground">{children}</p>
}

/**
 * Ô Mã BDM BTP (plan điều 61, L07): gõ để tìm trong danh mục định mức của mã hàng (gợi ý sẵn có của trình duyệt, cùng cách
 * ô tra cứu của bảy khối bên Đơn). Mã chưa có trong danh mục vẫn ghi được, máy chỉ nhắc.
 */
function BomCodeField({
  value,
  productId,
  onChange,
}: {
  value: string
  productId: number | null
  onChange: (value: string) => void
}) {
  const listId = useId()
  const keyword = useDebouncedValue(value.trim(), 250)
  const { data: options, isFetching } = useRequestBomLookup(keyword, productId)
  const unknown =
    Boolean(value.trim()) &&
    !isFetching &&
    options != null &&
    !options.some((option) => option.value === value.trim())
  return (
    <EditField id="request-line-bdm_btp_code" label="Mã BDM BTP">
      <Input
        id="request-line-bdm_btp_code"
        list={listId}
        placeholder="Gõ để tìm định mức"
        maxLength={50}
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
      <datalist id={listId}>
        {(options ?? []).map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </datalist>
      {unknown && (
        <p className="text-xs text-amber-700 dark:text-amber-400">
          Mã chưa có trong danh mục định mức
        </p>
      )}
    </EditField>
  )
}
