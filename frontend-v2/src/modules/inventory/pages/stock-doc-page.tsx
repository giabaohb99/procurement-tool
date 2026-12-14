import { useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQueryClient } from '@tanstack/react-query'
import { Ban, BookCheck, Check, ClipboardList, Save, Send, Undo2, X } from 'lucide-react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { useAuthStore } from '@/core/auth/auth-store'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { STOCK_BUCKET, STOCK_DOC_STATUS, STOCK_DOC_STATUS_CODE as S, labelOf } from '@/shared/constants/statuses'
import { getCrudRootKey } from '@/shared/crud'
import { DecisionTimeline } from '@/shared/decision-timeline'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { SectionHeading } from '@/shared/ui/section-heading'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { STOCK_DOC_API, stockDocApi } from '../api/stock-doc-api'
import { StockDocLines } from '../components/stock-doc-lines'
import { type RequesterFields, StockDocRequesterCard } from '../components/stock-doc-requester-card'
import { StockDocShortage } from '../components/stock-doc-shortage'
import { stockDocStatusVariant } from '../config/stock-doc-crud'
import { useWarehouseOptions } from '../hooks/use-inventory-catalog'
import { useActiveTxnTypes, useStockDoc, useStockDocPickOptions } from '../hooks/use-stock-docs'
import type { StockDoc, StockDocInput, StockDocLine } from '../types/stock-doc'
import { EMPTY_LINE, isManualTxnType, needsPrice, warehouseNeeds } from '../utils/stock-doc-rules'

const today = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Ho_Chi_Minh' })
const EDITABLE: number[] = [S.DRAFT, S.RETURNED]
const CANCELLABLE: number[] = [S.DRAFT, S.RETURNED, S.PENDING, S.APPROVED]
type ReasonAction = 'cancel' | 'return' | 'reject'

const REASON_DIALOG: Record<ReasonAction, { title: string; description: string; confirm: string; done: string }> = {
  cancel: { title: 'Hủy phiếu kho', description: 'Phiếu hủy không trình, không ghi sổ được nữa.', confirm: 'Hủy phiếu', done: 'Đã hủy phiếu' },
  return: {
    title: 'Trả lại người lập',
    description: 'Người lập sửa phiếu rồi trình lại. Ghi rõ cần sửa gì.',
    confirm: 'Trả lại',
    done: 'Đã trả lại phiếu',
  },
  reject: { title: 'Từ chối phiếu kho', description: 'Phiếu bị từ chối thành Đã hủy.', confirm: 'Từ chối', done: 'Đã từ chối phiếu' },
}

/**
 * Trang phiếu kho (kế hoạch 261128 P3): `/new` lập phiếu, `/:id` xem phiếu. Chốt 01/12/2026: phần đầu đủ ô như YCMH (người lập
 * khóa cứng, trưởng bộ phận, người duyệt, công ty sở hữu, nội dung); mọi phiếu qua Trưởng bộ phận duyệt rồi Điều phối kho mới ghi
 * sổ. Tồn tách theo công ty sở hữu: thiếu thì khối Thiếu tồn gợi ý lập phiếu chuyển công ty.
 */
export function StockDocPage() {
  const { id } = useParams()
  const docId = Number(id ?? 0)
  const { data: doc, isLoading, isError } = useStockDoc(docId)
  if (id && isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (id && (isError || !doc)) return <NotFoundPage />
  return <StockDocEditor key={doc?.updated_at ?? 'new'} doc={doc} />
}

function StockDocEditor({ doc }: { doc?: StockDoc }) {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const { can } = usePermission()
  const userId = useAuthStore((s) => s.user?.id)
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const [reasonAction, setReasonAction] = useState<ReasonAction | null>(null)
  const isRequester = !doc || doc.created_by === userId
  const editable = (!doc || EDITABLE.includes(doc.status)) && (doc ? isRequester || can('stock_doc', 'write') : can('stock_doc', 'create'))

  const { data: pick } = useStockDocPickOptions()
  const me = pick?.requester
  const [req, setReq] = useState<RequesterFields>({
    companyId: doc?.company_id ?? 0,
    headId: doc?.head_of_dept_id ?? 0,
    approverUserId: doc?.approver_user_id ?? 0,
    content: doc?.reason ?? '',
  })
  //  Phiếu mới: điền mặc định từ tài khoản khi dữ liệu về (công ty của hồ sơ, trưởng phòng của bộ phận).
  const [defaultsApplied, setDefaultsApplied] = useState(!!doc)
  if (!defaultsApplied && me) {
    setDefaultsApplied(true)
    setReq((r) => ({ ...r, companyId: r.companyId || me.company_id, headId: r.headId || me.head_of_dept_id }))
  }

  const [txnTypeId, setTxnTypeId] = useState(doc?.txn_type_id ?? 0)
  const [docDate, setDocDate] = useState(doc?.doc_date ?? today())
  const [fromWh, setFromWh] = useState(doc?.from_warehouse_code ?? '')
  const [toWh, setToWh] = useState(doc?.to_warehouse_code ?? '')
  const [counterCompanyId, setCounterCompanyId] = useState(doc?.counter_company_id ?? 0)
  const [receiver, setReceiver] = useState(doc?.receiver ?? '')
  const [priceNote, setPriceNote] = useState(doc?.price_note ?? '')
  const [lines, setLines] = useState<StockDocLine[]>(doc?.lines?.length ? doc.lines : [{ ...EMPTY_LINE }])
  const [dirty, setDirty] = useState(false)

  const { data: types } = useActiveTxnTypes()
  const { data: warehouses } = useWarehouseOptions()
  const tt =
    types?.items.find((t) => t.id === txnTypeId) ??
    (doc ? { direction: doc.direction, is_transfer: doc.is_transfer, is_company_transfer: doc.is_company_transfer } : undefined)
  const isCompanyTransfer = !!tt?.is_company_transfer
  const needs = warehouseNeeds(tt)
  const showPrice = needsPrice(tt)
  const whOptions = (warehouses?.items ?? []).map((w) => ({ value: w.code, label: `${w.code} — ${w.name}` }))
  const companyOptions = (pick?.companies ?? []).map((c) => ({ value: String(c.id), label: `${c.code} — ${c.name}` }))
  const touch = <V,>(set: (v: V) => void) => (v: V) => {
    set(v)
    setDirty(true)
  }

  const run = async (label: string, call: () => Promise<StockDoc>, after?: (saved: StockDoc) => void) => {
    if (busyRef.current) return
    busyRef.current = true
    setBusy(true)
    try {
      const saved = await call()
      qc.setQueryData(queryKeys.inventory.stockDoc(saved.id), saved)
      void qc.invalidateQueries({ queryKey: getCrudRootKey(STOCK_DOC_API) })
      void qc.invalidateQueries({ queryKey: queryKeys.decisions.byRecord(STOCK_DOC_API, saved.id) })
      void qc.invalidateQueries({ queryKey: queryKeys.inventory.all })
      toast.success(label)
      setDirty(false)
      after?.(saved)
    } catch {
      //  Câu lỗi của máy chủ (thiếu tồn, tồn âm, thiếu người duyệt…) đã được lớp gọi API báo.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  const body = (): StockDocInput => ({
    doc_date: docDate,
    txn_type_id: txnTypeId,
    company_id: req.companyId,
    head_of_dept_id: req.headId,
    approver_user_id: req.approverUserId,
    counter_company_id: isCompanyTransfer ? counterCompanyId : 0,
    from_warehouse_code: needs.from ? fromWh : '',
    to_warehouse_code: needs.to ? toWh : isCompanyTransfer ? fromWh : '',
    receiver: receiver.trim(),
    reason: req.content.trim(),
    price_note: isCompanyTransfer ? priceNote.trim() : '',
    lines: lines
      .filter((ln) => ln.product_code)
      .map((ln) => ({
        product_code: ln.product_code,
        qty: Number(String(ln.qty).replace(',', '.')),
        unit_price: showPrice ? Number(String(ln.unit_price || 0).replace(',', '.')) : 0,
        note: ln.note,
      })),
  })

  const save = () => {
    if (!txnTypeId) {
      toast.error('Chọn loại giao dịch trước khi lưu')
      return
    }
    if (doc) {
      const { txn_type_id: _locked, ...patch } = body()
      void _locked
      void run('Đã lưu phiếu', () => stockDocApi.update(doc.id, patch))
    } else {
      void run('Đã lập phiếu nháp', () => stockDocApi.create(body()), (saved) =>
        navigate(appRoutes.inventory.stockDocDetail(saved.id), { replace: true }),
      )
    }
  }

  const statusBadge = doc ? (
    <Badge variant={stockDocStatusVariant(doc.status)}>{labelOf(STOCK_DOC_STATUS, String(doc.status))}</Badge>
  ) : undefined
  //  Người duyệt được chọn (kể cả người lập tự chọn mình khi có quyền duyệt — chốt 03/12/2026), hoặc người có quyền duyệt
  //  khác người lập. Máy chủ kiểm lại phạm vi.
  const isApprover =
    !!doc &&
    can('stock_doc', 'approve') &&
    (doc.approver_user_id === userId || doc.created_by !== userId)
  const hasOutSide = !!doc && (doc.is_company_transfer || doc.is_transfer || needs.from)
  const companyName = (cid?: number) => pick?.companies.find((c) => c.id === cid)?.code ?? ''

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.inventory.stockDocs}
        backLabel="Danh sách phiếu kho"
        title={doc ? `${doc.code} · ${doc.txn_type_name}` : 'Lập phiếu kho'}
        badges={statusBadge}
      />
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <StockDocRequesterCard
            requester={{
              name: doc ? doc.requester || doc.creator_name : (me?.name ?? ''),
              department: doc ? (doc.department_name ?? '') : (me?.department_name ?? ''),
              position: doc ? (doc.requester_position ?? '') : (me?.position ?? ''),
            }}
            value={req}
            display={{
              company: doc?.company_name || companyName(doc?.company_id),
              head: doc?.head_of_dept ?? '',
              approver: doc?.approver_name ?? '',
            }}
            options={pick}
            editable={editable}
            onChange={(patch) => {
              setReq((r) => ({ ...r, ...patch }))
              setDirty(true)
            }}
          />

          {doc?.status === S.RETURNED && doc.return_note && (
            <Card className="gap-1 border-warning/50 bg-warning/5 p-4 text-sm">
              <span className="font-medium">Bị trả lại: cần sửa</span>
              <span className="whitespace-pre-line text-muted-foreground">{doc.return_note}</span>
            </Card>
          )}

          <Card className="gap-4 p-5">
            <SectionHeading>Thông tin phiếu</SectionHeading>
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="sd-type" className="flex items-center gap-1">
                  Loại giao dịch {editable && !doc && <RequiredMark />}
                </Label>
                {editable && !doc ? (
                  <SearchSelect
                    id="sd-type"
                    value={txnTypeId ? String(txnTypeId) : ''}
                    options={(types?.items ?? []).filter(isManualTxnType).map((t) => ({
                      value: String(t.id),
                      label: `${t.name} · tồn ${labelOf(STOCK_BUCKET, String(t.bucket)).toLowerCase()}`,
                    }))}
                    placeholder="Chọn loại giao dịch…"
                    onChange={(v) => touch(setTxnTypeId)(v ? Number(v) : 0)}
                  />
                ) : (
                  <ReadOnlyValue>{doc?.txn_type_name || '—'}</ReadOnlyValue>
                )}
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="sd-date">Ngày phiếu</Label>
                {editable ? (
                  <DatePicker id="sd-date" value={docDate} clearable={false} onChange={(v) => touch(setDocDate)(v || today())} />
                ) : (
                  <ReadOnlyValue>{formatDate(doc?.doc_date)}</ReadOnlyValue>
                )}
              </div>
              {isCompanyTransfer && (
                <div className="space-y-1.5">
                  <Label htmlFor="sd-counter" className="flex items-center gap-1">
                    Công ty chuyển đi {editable && <RequiredMark />}
                  </Label>
                  {editable ? (
                    <SearchSelect
                      id="sd-counter"
                      value={counterCompanyId ? String(counterCompanyId) : ''}
                      options={companyOptions.filter((o) => o.value !== String(req.companyId))}
                      placeholder="Chọn công ty có hàng…"
                      onChange={(v) => touch(setCounterCompanyId)(v ? Number(v) : 0)}
                    />
                  ) : (
                    <ReadOnlyValue>{doc?.counter_company_name || '—'}</ReadOnlyValue>
                  )}
                </div>
              )}
              {needs.from && (
                <div className="space-y-1.5">
                  <Label htmlFor="sd-from" className="flex items-center gap-1">
                    {isCompanyTransfer ? 'Kho' : 'Kho xuất'} {editable && <RequiredMark />}
                  </Label>
                  {editable ? (
                    <SearchSelect id="sd-from" value={fromWh} options={whOptions} placeholder="Chọn kho…" onChange={touch(setFromWh)} />
                  ) : (
                    <ReadOnlyValue>{doc?.from_warehouse_code}</ReadOnlyValue>
                  )}
                </div>
              )}
              {needs.to && (
                <div className="space-y-1.5">
                  <Label htmlFor="sd-to" className="flex items-center gap-1">
                    Kho nhập {editable && <RequiredMark />}
                  </Label>
                  {editable ? (
                    <SearchSelect id="sd-to" value={toWh} options={whOptions} placeholder="Chọn kho…" onChange={touch(setToWh)} />
                  ) : (
                    <ReadOnlyValue>{doc?.to_warehouse_code}</ReadOnlyValue>
                  )}
                </div>
              )}
              {doc?.source_doc_id ? (
                <div className="space-y-1.5">
                  <Label>Chuyển để đủ xuất phiếu</Label>
                  <ReadOnlyValue>
                    <Link className="text-primary underline-offset-2 hover:underline" to={appRoutes.inventory.stockDocDetail(doc.source_doc_id)}>
                      {doc.source_doc_code}
                    </Link>
                  </ReadOnlyValue>
                </div>
              ) : null}
              <div className="space-y-1.5">
                <Label htmlFor="sd-receiver">Người nhận / giao</Label>
                {editable ? (
                  <Input id="sd-receiver" maxLength={255} value={receiver} onChange={(e) => touch(setReceiver)(e.target.value)} />
                ) : (
                  <ReadOnlyValue>{doc?.receiver || '—'}</ReadOnlyValue>
                )}
              </div>
              {isCompanyTransfer && (
                <div className="space-y-1.5 md:col-span-2">
                  <Label htmlFor="sd-price-note">Lý do điều chỉnh giá chuyển</Label>
                  {editable ? (
                    <Input
                      id="sd-price-note"
                      maxLength={500}
                      value={priceNote}
                      placeholder="Bắt buộc khi đơn giá khác giá vốn của công ty chuyển đi"
                      onChange={(e) => touch(setPriceNote)(e.target.value)}
                    />
                  ) : (
                    <ReadOnlyValue>{doc?.price_note || '—'}</ReadOnlyValue>
                  )}
                </div>
              )}
              {doc?.brand_code ? (
                <div className="space-y-1.5">
                  <Label>Thương hiệu (phiếu cũ)</Label>
                  <ReadOnlyValue>{doc.brand_code}</ReadOnlyValue>
                </div>
              ) : null}
            </div>
          </Card>

          {doc && (
            <StockDocShortage
              docId={doc.id}
              enabled={hasOutSide && !doc.is_company_transfer && CANCELLABLE.includes(doc.status)}
              canCreate={can('stock_doc', 'create')}
            />
          )}

          <StockDocLines
            lines={lines}
            showPrice={showPrice}
            onChange={editable ? (next) => touch(setLines)(next) : undefined}
          />

          {editable && (
            <div className="flex flex-wrap items-center gap-2">
              <Button type="button" onClick={save} disabled={busy}>
                <Save />
                {doc ? 'Lưu phiếu' : 'Lập phiếu nháp'}
              </Button>
              {dirty && doc && <span className="text-xs text-muted-foreground">Có thay đổi chưa lưu — lưu trước khi trình duyệt.</span>}
            </div>
          )}
        </div>

        {doc && (
          <div className="space-y-5">
            <Card className="gap-3 p-5">
              <div className="-mx-5 -mt-1 flex items-center justify-between border-b px-5 pb-3">
                <span className="flex items-center gap-2 font-medium">
                  <ClipboardList className="size-4 text-primary" />
                  Trạng thái và thao tác
                </span>
                {statusBadge}
              </div>
              <p className="text-sm text-muted-foreground">
                {EDITABLE.includes(doc.status) &&
                  'Sửa được. Trình duyệt thì Trưởng phòng phê duyệt nhận việc; công ty sở hữu thiếu tồn thì chưa trình được.'}
                {doc.status === S.PENDING && `Chờ ${doc.approver_name || 'người duyệt'} duyệt.`}
                {doc.status === S.APPROVED &&
                  `${doc.approved_by_name || 'Đã'} duyệt lúc ${formatDateTime(doc.approved_at)}. Điều phối kho ghi sổ khi hàng thực nhập / xuất.`}
                {doc.status === S.POSTED &&
                  `Đã ghi sổ lúc ${formatDateTime(doc.posted_at)}${doc.posted_by_name ? ` (${doc.posted_by_name})` : ''}. Sai thì lập phiếu điều chỉnh.`}
                {doc.status === S.CANCELLED && 'Phiếu đã hủy.'}
              </p>
              <div className="flex flex-wrap gap-2">
                {EDITABLE.includes(doc.status) && editable && (
                  <Button
                    type="button"
                    disabled={busy || dirty}
                    onClick={() => void run('Đã trình duyệt', () => stockDocApi.submit(doc.id))}
                  >
                    <Send />
                    Trình duyệt
                  </Button>
                )}
                {doc.status === S.PENDING && isApprover && (
                  <>
                    <Button type="button" disabled={busy} onClick={() => void run('Đã duyệt phiếu', () => stockDocApi.approve(doc.id))}>
                      <Check />
                      Duyệt
                    </Button>
                    <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('return')}>
                      <Undo2 />
                      Trả lại
                    </Button>
                    <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('reject')}>
                      <X />
                      Từ chối
                    </Button>
                  </>
                )}
                {doc.status === S.APPROVED && can('stock_doc', 'write') && (
                  <Button type="button" disabled={busy} onClick={() => void run('Đã ghi sổ phiếu kho', () => stockDocApi.post(doc.id))}>
                    <BookCheck />
                    Ghi sổ
                  </Button>
                )}
                {CANCELLABLE.includes(doc.status) && (isRequester || can('stock_doc', 'cancel')) && (
                  <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('cancel')}>
                    <Ban />
                    Hủy phiếu
                  </Button>
                )}
              </div>
            </Card>
            <DecisionTimeline apiPath={STOCK_DOC_API} id={doc.id} />
            <DocumentComments entity="stock_doc" entityId={doc.id} />
            <AuditTimeline entity="stock_doc" entityId={doc.id} />
          </div>
        )}
      </div>

      {doc && reasonAction && (
        <ReasonConfirmDialog
          open
          onOpenChange={(open) => !open && setReasonAction(null)}
          title={REASON_DIALOG[reasonAction].title}
          description={REASON_DIALOG[reasonAction].description}
          confirmText={REASON_DIALOG[reasonAction].confirm}
          destructive={reasonAction !== 'return'}
          maxLength={500}
          pending={busy}
          onConfirm={(r) => {
            const call = {
              cancel: () => stockDocApi.cancel(doc.id, r),
              return: () => stockDocApi.returnToRequester(doc.id, r),
              reject: () => stockDocApi.reject(doc.id, r),
            }[reasonAction]
            void run(REASON_DIALOG[reasonAction].done, call, () => setReasonAction(null))
          }}
        />
      )}
    </PageContainer>
  )
}
