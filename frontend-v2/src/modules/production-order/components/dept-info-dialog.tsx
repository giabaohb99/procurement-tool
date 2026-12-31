import { ListChecks, Loader2 } from 'lucide-react'
import { useRef, useState, type ReactNode } from 'react'
import { toast } from 'sonner'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTimeSeconds } from '@/shared/utils/format-date'
import { productionReceiptApi } from '../api/production-receipt-api'
import { branchState } from '../config/branch-state'
import { useDeptInfo, useDeptMutations, useReadyDates } from '../hooks/use-production-orders'
import type { DeptInfo, DeptRow, OrderApprovalBranch, OrderDetailLine, OrderLineCheckKey, ProductionOrderDetail } from '../types/production-order'
import { countEmptyCells, emptyDraft, fillRows, deptCells, deptGroups, resultLabel, toDeptDrafts, usesCommonResult, type DeptRowDraft } from '../utils/dept-info'
import { formatQty } from '../utils/format-qty'
import { hasLineChecks } from '../utils/order-line-checks'
import { DateCellInput } from './date-cell-input'
import { DeptGroupInputs, ResultButtons } from './dept-field-inputs'
import { AutoSaveScopeContext, useAutoSave, useAutoSaveGuard } from '../hooks/use-auto-save'
import { AutoSaveError, AutoSaveMark, PlainField } from './detail-fields'
import { OrderLineCheckFields } from './order-line-checks'
import { ACTIVE_PANEL, PANEL } from '../config/layout-style'

/** Ô nhãn, vật tư bao bì nào hiện ở khung của bộ phận nào (plan điều 59, 61 L05). Mã thứ hai là của dữ liệu mẫu. */
const CHECK_KEYS: Record<string, OrderLineCheckKey[]> = {
  VTBB: ['label_approval', 'packaging_survey', 'label_plan_ref'],
  NVL: ['semi_plan_ref'],
  vt: ['label_approval', 'packaging_survey', 'label_plan_ref'],
  nl: ['semi_plan_ref'],
}

interface DeptInfoDialogProps {
  order: ProductionOrderDetail
  branches: OrderApprovalBranch[]
  /** Mã bộ phận (mã nhánh) đang mở; null là hộp đóng. */
  deptCode: string | null
  onSelect: (code: string) => void
  onDecide: (code: string, kind: 'return' | 'reject') => void
  onClose: () => void
}

/**
 * M9 *Khung của bộ phận* (plan điều 66, 69; hợp đồng mục 6.9). Dãy bảy bộ phận ở trên, chuyển qua lại không phải đóng mở và
 * chữ đang gõ dở của từng bộ phận được giữ. Xem thì chỉ hiện ô đã ghi; ghi thì ô xếp theo nhóm máy chủ trả, không viết
 * cứng ô nào. Tới lượt người xem duyệt thì bốn nút nằm ngay chân khung.
 */
export function DeptInfoDialog({ order, branches, deptCode, onSelect, onDecide, onClose }: DeptInfoDialogProps) {
  const { data } = useDeptInfo(order.id, deptCode)
  /** Bản đang gõ theo từng bộ phận; bộ phận chưa đụng tới thì không có mục. */
  const [drafts, setDrafts] = useState<Record<string, DeptRowDraft[]>>({})
  const dirty = Object.keys(drafts).length > 0
  //  Đổi bộ phận là đổi khóa truy vấn: chờ đúng gói của bộ phận đang chọn, không vẽ gói cũ dưới tên mới.
  const info = data?.dept_code === deptCode ? data : undefined
  const branch = branches.find((item) => item.dept_code === deptCode)

  const dropDraft = (code: string) => setDrafts(({ [code]: _saved, ...rest }) => rest)
  const close = () => {
    setDrafts({})
    onClose()
  }
  const { scope, guard } = useAutoSaveGuard()
  const requestClose = async () => {
    //  Câu hỏi về chữ chưa lưu đã gồm cả ô tự lưu bị hỏng, không hỏi hai lần.
    if (!dirty) return guard(close)
    const leave = await confirm({
      title: 'Đóng khung ghi',
      message: 'Bạn có thay đổi chưa lưu. Đóng thì mất những thay đổi đó.',
      confirmLabel: 'Đóng, không lưu',
      cancelLabel: 'Ghi tiếp',
    })
    if (leave) close()
  }

  return (
    <Dialog open={deptCode !== null} onOpenChange={(open) => !open && void requestClose()}>
      <DialogContent
        className="flex max-h-[92dvh] flex-col sm:max-w-5xl"
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus()
        }}
      >
        <DialogHeader className="shrink-0">
          <DialogTitle>
            {branch?.dept_name ?? 'Bộ phận'} · {order.code}
          </DialogTitle>
          <DialogDescription>{info ? subtitle(info, branch) : 'Đang tải...'}</DialogDescription>
        </DialogHeader>
        <nav aria-label="Các bộ phận" className="flex shrink-0 flex-wrap gap-1.5">
          {branches.map((item) => (
            <Button
              key={item.dept_code}
              type="button"
              size="sm"
              variant={item.dept_code === deptCode ? 'secondary' : 'ghost'}
              aria-current={item.dept_code === deptCode ? 'page' : undefined}
              //  Sang bộ phận khác là gỡ các ô tự lưu của bộ phận đang xem, nên cũng phải hỏi như đóng.
              onClick={() => guard(() => onSelect(item.dept_code))}
            >
              <span aria-hidden className={cn('size-2 rounded-full', branchState(item.state).dot)} />
              {item.dept_name}
              {drafts[item.dept_code] && <span className="text-xs text-muted-foreground">(chưa lưu)</span>}
            </Button>
          ))}
        </nav>
        {!info ? (
          <Skeleton className="h-48 w-full" />
        ) : (
          <AutoSaveScopeContext value={scope}>
            <DeptBody
              key={`${info.dept_code}-${info.locked}`}
              order={order}
              info={info}
              signing={Boolean(branch?.can_act) && info.can_edit}
              draft={drafts[info.dept_code]}
              onDraft={(rows) => setDrafts((now) => ({ ...now, [info.dept_code]: rows }))}
              onSaved={() => {
                //  Bộ phận khác còn chữ chưa lưu thì giữ khung mở.
                const others = Object.keys(drafts).some((code) => code !== info.dept_code)
                dropDraft(info.dept_code)
                if (!others) guard(close)
              }}
              onDecide={(kind) => onDecide(info.dept_code, kind)}
              onCancel={() => void requestClose()}
            />
          </AutoSaveScopeContext>
        )}
      </DialogContent>
    </Dialog>
  )
}

function subtitle(info: DeptInfo, branch?: OrderApprovalBranch): string {
  if (info.locked) {
    const by = [info.approved_at && `ngày ${formatDateTimeSeconds(info.approved_at)}`, info.approved_by_name].filter(Boolean).join(', ')
    return `Đã duyệt${by && ` ${by}`}. Phần này đã khóa${info.can_edit_dates ? ', trừ các ô ghi Tự lưu' : ''}.`
  }
  if (branch?.can_act && info.can_edit) return 'Đang chờ bạn duyệt'
  if (info.can_edit) return 'Ghi trước được, tới lượt mới duyệt'
  return `${branchState(branch?.state ?? 1).label}, chỉ xem`
}

export function DeptBody({
  order,
  info,
  signing,
  draft,
  onDraft,
  onSaved,
  onLevel,
  onDecide,
  onCancel,
}: {
  order: ProductionOrderDetail
  info: DeptInfo
  /** Đang tới lượt người xem duyệt nhánh này. */
  signing: boolean
  draft: DeptRowDraft[] | undefined
  onDraft: (rows: DeptRowDraft[]) => void
  onSaved: () => void
  /** Có thì tách hai nút duyệt: để xuất đơn, và duyệt đủ (chủ dự án 30/12). */
  onLevel?: (level: 'export' | 'full') => void
  onDecide: (kind: 'return' | 'reject') => void
  onCancel: () => void
}) {
  const [comment, setComment] = useState('')
  const { save, approve } = useDeptMutations(order.id)
  const busyRef = useRef(false)
  const pending = save.isPending || approve.isPending
  const rows = draft ?? toDeptDrafts(info)

  const patchRow = (index: number, patch: Partial<DeptRowDraft>) =>
    onDraft(rows.map((row, position) => (position === index ? { ...row, ...patch } : row)))

  /**
   * Số mẫu Lab là ô của dòng đơn nên đi đường riêng, lưu TRƯỚC (điều 61, L17): gửi lại vẫn ra một kết quả, phần bộ phận có
   * hỏng thì bấm Lưu lại là xong.
   */
  const saveSamples = async () => {
    for (const [index, row] of rows.entries()) {
      if (row.qty_sample !== undefined && row.qty_sample !== Number(info.rows[index].qty_sample)) {
        await productionReceiptApi.saveQty(order.id, row.order_line_id, { qty_sample: String(row.qty_sample) })
      }
    }
  }
  const inputs = () => rows.map(({ qty_sample: _own, ...row }) => row)

  const run = async (action: () => Promise<unknown>) => {
    if (busyRef.current) return
    busyRef.current = true
    try {
      await saveSamples()
      await action()
      onSaved()
    } catch {
      // Lỗi đã được hook hoặc httpClient báo; giữ khung để sửa.
    } finally {
      busyRef.current = false
    }
  }

  /**
   * Plan điều 40: duyệt xong thì khối bị khóa, nên còn ô chưa ghi thì hỏi TRƯỚC khi gửi. Máy chủ vẫn trả warnings sau
   * khi duyệt (dòng chưa ở trạng thái đạt) và hook hiện thông báo vàng.
   */
  const approveWithCheck = async (level?: 'export' | 'full') => {
    const empty = countEmptyCells(info, rows)
    if (empty > 0) {
      const ok = await confirm({
        title: `Duyệt phần ${info.dept_name}`,
        message: `Còn ${empty} ô chưa ghi. Duyệt xong phần này bị khóa, không sửa được nữa. Vẫn duyệt?`,
        confirmLabel: 'Vẫn duyệt',
        cancelLabel: 'Ghi tiếp',
      })
      if (!ok) return
    }
    await run(async () => {
      await approve.mutateAsync({ code: info.dept_code, rows: inputs(), comment: comment.trim() })
      if (level) onLevel?.(level)
    })
  }

  return (
    <>
      <div className="-mx-6 min-h-0 flex-1 space-y-3 overflow-y-auto px-6">
        {info.can_edit && info.rows.length > 1 && <QuickFill info={info} rows={rows} onFill={onDraft} />}
        {info.rows.map((row, index) => {
          const line = order.lines.find((item) => item.id === row.order_line_id)
          return (
            <section key={row.order_line_id} className={cn('space-y-3', PANEL)} aria-label={`Dòng ${index + 1}`}>
              <RowHead info={info} row={row} />
              {info.can_edit ? (
                <RowForm info={info} row={rows[index]} productId={line?.product_id} unit={row.unit_name.toLowerCase()} position={index + 1} onPatch={(patch) => patchRow(index, patch)} />
              ) : (
                <RowView orderId={order.id} info={info} row={row} position={index + 1} />
              )}
              <RowChecks order={order} line={line} deptCode={info.dept_code} />
            </section>
          )
        })}
        {signing && (
          <div className="space-y-1.5">
            <Label htmlFor="dept-approve-comment">Ý kiến khi duyệt (không bắt buộc)</Label>
            <Textarea id="dept-approve-comment" rows={2} maxLength={500} value={comment} onChange={(event) => setComment(event.target.value)} />
          </div>
        )}
      </div>

      <DialogFooter className="shrink-0">
        <Button type="button" variant="outline" disabled={pending} onClick={onCancel}>
          Đóng
        </Button>
        {signing && (
          <>
            <Button type="button" variant="outline" disabled={pending} onClick={() => onDecide('return')}>
              Trả lại
            </Button>
            <Button type="button" variant="outline" className="text-destructive" disabled={pending} onClick={() => onDecide('reject')}>
              Từ chối
            </Button>
          </>
        )}
        {info.can_edit && (
          <Button
            type="button"
            variant={signing ? 'outline' : 'default'}
            disabled={pending}
            onClick={() => void run(() => save.mutateAsync({ code: info.dept_code, rows: inputs() }))}
          >
            {save.isPending && <Loader2 className="size-4 animate-spin" />}
            Lưu
          </Button>
        )}
        {signing && onLevel && (
          <Button type="button" variant="outline" disabled={pending} onClick={() => void approveWithCheck('export')}>
            Lưu và duyệt để xuất đơn
          </Button>
        )}
        {signing && (
          <Button type="button" disabled={pending} onClick={() => void approveWithCheck(onLevel && 'full')}>
            {approve.isPending && <Loader2 className="size-4 animate-spin" />}
            {onLevel ? 'Lưu và duyệt đủ' : 'Lưu và duyệt'}
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

/**
 * *Nhập nhanh cho nhiều sản phẩm*: ghi một lần, chọn sản phẩm rồi điền xuống; ô để trống thì không đụng tới phần đã ghi của
 * từng sản phẩm. Điền xong vẫn sửa riêng được, bấm Lưu hoặc Duyệt mới gửi máy chủ.
 */
function QuickFill({ info, rows, onFill }: { info: DeptInfo; rows: DeptRowDraft[]; onFill: (rows: DeptRowDraft[]) => void }) {
  const [open, setOpen] = useState(false)
  const [common, setCommon] = useState(emptyDraft)
  const [picked, setPicked] = useState<ReadonlySet<number>>(() => new Set(rows.map((row) => row.order_line_id)))
  const all = picked.size === rows.length
  const toggle = (id: number) => setPicked((now) => (now.has(id) ? new Set([...now].filter((item) => item !== id)) : new Set([...now, id])))
  if (!open) {
    return (
      <Button type="button" onClick={() => setOpen(true)}>
        <ListChecks className="size-4" />
        Nhập nhanh cho {rows.length} sản phẩm
      </Button>
    )
  }
  return (
    <section aria-label="Nhập nhanh cho nhiều sản phẩm" className={cn('space-y-3', ACTIVE_PANEL)}>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm">
        <b>Ghi chung cho</b>
        <label className="flex items-center gap-1.5">
          <Checkbox checked={all} onCheckedChange={() => setPicked(new Set(all ? [] : rows.map((row) => row.order_line_id)))} />
          Tất cả
        </label>
        {info.rows.map((row) => (
          <label key={row.order_line_id} className="flex items-center gap-1.5" title={row.product_name}>
            <Checkbox checked={picked.has(row.order_line_id)} onCheckedChange={() => toggle(row.order_line_id)} />
            {row.product_code} {row.product_name}
          </label>
        ))}
      </div>
      <RowForm info={info} row={common} productId={undefined} unit="" position={0} onPatch={(patch) => setCommon((now) => ({ ...now, ...patch }))} />
      <div className="flex flex-wrap items-center justify-end gap-2">
        <p className="mr-auto text-xs text-muted-foreground">Ô để trống thì giữ nguyên phần đã ghi của từng sản phẩm.</p>
        <Button type="button" variant="outline" onClick={() => setOpen(false)}>
          Đóng nhập nhanh
        </Button>
        <Button
          type="button"
          disabled={picked.size === 0}
          onClick={() => {
            onFill(fillRows(rows, common, picked))
            toast.success(`Đã điền vào ${picked.size} sản phẩm, xem lại bên dưới rồi bấm Lưu hoặc Duyệt`)
            setOpen(false)
          }}
        >
          Điền vào {picked.size} sản phẩm
        </Button>
      </div>
    </section>
  )
}

function RowHead({ info, row }: { info: DeptInfo; row: DeptRow }) {
  const result = resultLabel(info, row.state)
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm">
      <b>{row.product_code}</b>
      <span>{row.product_name}</span>
      <span className="text-muted-foreground">
        {formatQty(row.qty_ordered)} {row.unit_name.toLowerCase()}
      </span>
      {!info.can_edit && (
        <Badge variant="outline" className={cn('ml-auto border-transparent', TONE_CLASS[result.done ? 'done' : 'neutral'])}>
          {result.text}
        </Badge>
      )}
    </div>
  )
}

/** Chế độ xem: chỉ ô đã ghi, dạng chữ thường; ô trống gom một dòng *Chưa ghi: ...* (plan điều 66). */
function RowView({ orderId, info, row, position }: { orderId: number; info: DeptInfo; row: DeptRow; position: number }) {
  //  Khối đã duyệt mà người xem còn sửa được ngày đủ thì hai ngày hiện thành ô, không nằm trong danh sách chữ.
  const editDates = Boolean(info.can_edit_dates)
  const cells = deptCells(info, row).filter((cell) => !(editDates && cell.key.startsWith('ready_date_')))
  const filled = cells.filter((cell) => cell.value)
  const missing = cells.filter((cell) => !cell.value)
  const nothing = filled.length === 0 && row.state === 0 && row.qty_sample === undefined && !info.locked
  return (
    <div className="space-y-3">
      {editDates && <LockedReadyDates orderId={orderId} info={info} row={row} position={position} />}
      {(filled.length > 0 || row.qty_sample !== undefined) && (
        <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
          {row.qty_sample !== undefined && (
            <PlainField label="Mẫu Lab">
              {formatQty(row.qty_sample)} {row.unit_name.toLowerCase()}
            </PlainField>
          )}
          {filled.map((cell) => (
            <PlainField key={cell.key} label={cell.label} multiline>
              {cell.isDate ? formatDate(cell.value) : (cell.options?.find((option) => option.value === cell.value)?.label ?? cell.value)}
            </PlainField>
          ))}
        </div>
      )}
      {nothing ? (
        <p className="text-xs text-muted-foreground">Bộ phận chưa ghi gì cho sản phẩm này.</p>
      ) : (
        missing.length > 0 && <p className="text-xs text-muted-foreground">Chưa ghi: {missing.map((cell) => cell.label).join(', ')}</p>
      )}
    </div>
  )
}

/** Hai ngày đủ của khối đã duyệt, chỉ bộ phận đó sửa được; đổi là lưu ngay và có trong lịch sử (điều 61, L16). */
function LockedReadyDates({ orderId, info, row, position }: { orderId: number; info: DeptInfo; row: DeptRow; position: number }) {
  const save = useReadyDates(orderId, info.dept_code)
  const group = deptGroups(info).find((item) => item.layout === 'ready_dates')
  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {(group?.items ?? []).map((item) => (
        <LockedReadyDate
          key={item.key}
          label={item.label.toLowerCase()}
          position={position}
          field={item.key}
          value={row[item.key] ?? ''}
          onSave={(value) => save.mutateAsync({ order_line_id: row.order_line_id, [item.key]: value })}
        />
      ))}
    </div>
  )
}

function LockedReadyDate({
  label,
  position,
  field,
  value,
  onSave,
}: {
  label: string
  position: number
  field: string
  value: string
  onSave: (value: string | null) => Promise<unknown>
}) {
  const state = useAutoSave(onSave, field)
  return (
    <div className="min-w-0 space-y-1">
      <p className="flex items-center gap-2 text-xs text-muted-foreground">
        Ngày đủ ({label}) <AutoSaveMark state={state} />
      </p>
      <DateCellInput
        aria-label={`Ngày đủ (${label}) dòng ${position}`}
        className={state.failed ? '[&_input]:border-destructive' : undefined}
        value={value}
        onChange={(next) => state.save(next || null)}
        onUnchanged={state.failed ? state.clear : undefined}
      />
      <AutoSaveError state={state} />
    </div>
  )
}

/** Chế độ ghi: tên nhóm bên trái, ô bên phải. */
function RowForm({
  info,
  row,
  productId,
  unit,
  position,
  onPatch,
}: {
  info: DeptInfo
  row: DeptRowDraft
  productId: number | undefined
  unit: string
  position: number
  onPatch: (patch: Partial<DeptRowDraft>) => void
}) {
  const common = usesCommonResult(info)
  const resultTitle = common ? 'Kết quả cho sản phẩm' : 'Tình trạng tồn'
  return (
    <div className="space-y-3">
      <FormGroup title={resultTitle}>
        <ResultButtons
          options={info.state_options}
          value={row.state}
          ariaLabel={`${resultTitle} dòng ${position}`}
          onChange={(state) => onPatch({ state })}
        />
        {common && row.state === 0 && (
          <p className="mt-1 text-xs text-muted-foreground">Không chọn thì lúc bấm Lưu và duyệt máy ghi Duyệt.</p>
        )}
      </FormGroup>
      {row.qty_sample !== undefined && (
        <FormGroup title={`Mẫu Lab (${unit})`}>
          <NumberInput
            className="w-40"
            aria-label={`Số lượng mẫu dòng ${position}`}
            value={row.qty_sample}
            onChange={(qty_sample) => onPatch({ qty_sample })}
          />
        </FormGroup>
      )}
      {deptGroups(info).map((group) => (
        <FormGroup key={group.code} title={group.name}>
          <DeptGroupInputs info={info} group={group} row={row} productId={productId} position={position} onPatch={onPatch} />
        </FormGroup>
      ))}
    </div>
  )
}

function FormGroup({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="grid gap-x-4 gap-y-1.5 sm:grid-cols-[10rem_minmax(0,1fr)]">
      <p className="pt-1.5 text-sm font-medium">{title}</p>
      <div className="min-w-0">{children}</div>
    </div>
  )
}

/** Bốn ô nhãn và dự trù của dòng đơn, cùng nguồn với popup dòng; đổi được cả khi khối đã duyệt. */
function RowChecks({ order, line, deptCode }: { order: ProductionOrderDetail; line: OrderDetailLine | undefined; deptCode: string }) {
  const keys = CHECK_KEYS[deptCode]
  if (!keys || !line || !hasLineChecks(line)) return null
  return (
    <div className="grid gap-x-4 gap-y-3 border-t pt-3 sm:grid-cols-2 lg:grid-cols-3">
      <OrderLineCheckFields
        orderId={order.id}
        lineId={line.id}
        values={line}
        editable={line.can_set_checks ?? []}
        keys={keys}
        idPrefix={`dept-check-${line.id}`}
      />
    </div>
  )
}
