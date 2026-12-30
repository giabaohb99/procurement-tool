import { Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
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
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate } from '@/shared/utils/format-date'
import { useDeptInfo, useDeptMutations } from '../hooks/use-production-orders'
import type { DeptField, DeptInfo, DeptRowInput } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { DateCellInput } from './date-cell-input'

interface DeptInfoDialogProps {
  orderId: number
  /** Số đơn cho tiêu đề *Pháp lý: thông tin ghi cho DHSX…* như bản mẫu. */
  orderCode?: string
  /** Mã bộ phận (mã nhánh); null là hộp đóng. */
  deptCode: string | null
  /** Mở từ nút *Duyệt* của lưới: có ô ý kiến và nút *Lưu và duyệt*. */
  approving: boolean
  onClose: () => void
}

/**
 * M9 *Khung ghi của bộ phận* (thiết kế màn hình mục 5.4, hợp đồng mục 6.9). Mỗi dòng đơn một khối; ô dựng theo định
 * nghĩa máy chủ trả (chữ, ngày, số, chọn), không viết cứng ô nào. Người của bộ phận, chưa duyệt: Lưu; mở từ Duyệt thêm
 * Lưu và duyệt; đã duyệt hoặc người khác: chỉ xem.
 */
export function DeptInfoDialog({
  orderId,
  orderCode,
  deptCode,
  approving,
  onClose,
}: DeptInfoDialogProps) {
  const { data, isLoading } = useDeptInfo(orderId, deptCode)
  //  Có sửa chưa lưu thì hỏi trước khi đóng (Đóng, Esc, bấm ra ngoài): khối Nguyên liệu hơn mười ô mỗi dòng.
  const dirtyRef = useRef(false)
  const requestClose = async () => {
    if (dirtyRef.current) {
      const leave = await confirm({
        title: 'Đóng khung ghi',
        message: 'Bạn có thay đổi chưa lưu. Đóng thì mất những thay đổi đó.',
        confirmLabel: 'Đóng, không lưu',
        cancelLabel: 'Ghi tiếp',
      })
      if (!leave) return
    }
    dirtyRef.current = false
    onClose()
  }
  return (
    <Dialog open={deptCode !== null} onOpenChange={(open) => !open && void requestClose()}>
      <DialogContent className="sm:max-w-4xl">
        <DialogHeader>
          <DialogTitle>
            {data
              ? `${data.dept_name}: thông tin ghi cho ${orderCode ?? 'đơn'}`
              : 'Thông tin bộ phận'}
          </DialogTitle>
          <DialogDescription>{data ? subtitle(data) : 'Đang tải...'}</DialogDescription>
        </DialogHeader>
        {isLoading || !data ? (
          <Skeleton className="h-48 w-full" />
        ) : (
          <DeptForm
            key={`${data.dept_code}-${data.locked}`}
            orderId={orderId}
            info={data}
            approving={approving}
            onDirty={() => (dirtyRef.current = true)}
            onCancel={() => void requestClose()}
            onDone={() => {
              dirtyRef.current = false
              onClose()
            }}
          />
        )}
      </DialogContent>
    </Dialog>
  )
}

function subtitle(info: DeptInfo): string {
  if (info.locked) {
    const by = [info.approved_at && `ngày ${formatDate(info.approved_at)}`, info.approved_by_name]
      .filter(Boolean)
      .join(', ')
    return by ? `Đã duyệt ${by} · Đã duyệt nên khóa` : 'Đã duyệt nên khóa'
  }
  return info.can_edit ? 'Chỉ bộ phận này sửa được' : 'Chỉ xem'
}

/** Ô chỉ xem còn trống ghi *(chưa có)* như bản mẫu, để không lẫn với ô chưa tải. */
function Empty() {
  return <span className="text-muted-foreground">(chưa có)</span>
}

function toInputs(info: DeptInfo): DeptRowInput[] {
  return info.rows.map((row) => ({
    order_line_id: row.order_line_id,
    state: row.state,
    ready_date_internal: row.ready_date_internal,
    ready_date_tax: row.ready_date_tax,
    values: { ...row.values },
  }))
}

function DeptForm({
  orderId,
  info,
  approving,
  onDirty,
  onCancel,
  onDone,
}: {
  orderId: number
  info: DeptInfo
  approving: boolean
  onDirty: () => void
  onCancel: () => void
  onDone: () => void
}) {
  const [rows, setRows] = useState<DeptRowInput[]>(() => toInputs(info))
  const [comment, setComment] = useState('')
  const { save, approve } = useDeptMutations(orderId)
  const busyRef = useRef(false)
  const editable = info.can_edit
  const pending = save.isPending || approve.isPending

  const patchRow = (index: number, patch: Partial<DeptRowInput>) => {
    onDirty()
    setRows((current) =>
      current.map((row, position) => (position === index ? { ...row, ...patch } : row)),
    )
  }
  const patchValue = (index: number, key: string, value: string | null) => {
    onDirty()
    setRows((current) =>
      current.map((row, position) =>
        position === index ? { ...row, values: { ...row.values, [key]: value } } : row,
      ),
    )
  }

  const run = async (action: () => Promise<unknown>) => {
    if (busyRef.current) return
    busyRef.current = true
    try {
      await action()
      onDone()
    } catch {
      // Lỗi đã được hook hoặc httpClient báo; giữ hộp để sửa.
    } finally {
      busyRef.current = false
    }
  }

  /**
   * Plan điều 40: duyệt xong thì khối bị khóa, nên còn ô chưa ghi thì hỏi TRƯỚC khi gửi. Máy chủ vẫn trả warnings sau
   * khi duyệt (dòng chưa ở trạng thái đạt) và hook hiện thông báo vàng.
   */
  const approveWithCheck = async () => {
    const empty = countEmptyCells(info, rows)
    if (empty > 0) {
      const ok = await confirm({
        title: `Duyệt phần ${info.dept_name}`,
        //  Plan điều 69: máy ghi Duyệt cho dòng chưa chọn trạng thái, trừ khối Nguyên liệu (phải tự chọn tình trạng tồn).
        message: `Còn ${empty} ô chưa ghi.${['nl', 'nvl'].includes(info.dept_code.toLowerCase()) ? '' : ' Dòng chưa chọn trạng thái sẽ được ghi Duyệt.'} Duyệt xong phần này bị khóa, không sửa được nữa. Vẫn duyệt?`,
        confirmLabel: 'Vẫn duyệt',
        cancelLabel: 'Ghi tiếp',
      })
      if (!ok) return
    }
    await run(() => approve.mutateAsync({ code: info.dept_code, rows, comment: comment.trim() }))
  }

  return (
    <>
      <div className="space-y-3">
        {info.rows.map((row, index) => {
          const draft = rows[index]
          const prefix = `dòng ${index + 1}`
          return (
            <section
              key={row.order_line_id}
              className="rounded-md border p-3"
              aria-label={`Dòng ${index + 1}`}
            >
              <h3 className="mb-2 text-sm font-medium">
                Dòng {index + 1}: {row.product_code} {row.product_name}
                <span className="ml-2 text-xs font-normal text-muted-foreground">
                  SL đặt {formatQty(row.qty_ordered)} {row.unit_name.toLowerCase()}
                </span>
              </h3>
              <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-4">
                <div className="min-w-0">
                  <Label className="mb-1.5">Trạng thái của bộ phận cho dòng này</Label>
                  {editable ? (
                    <Select
                      //  Mã 0 (chưa chọn) máy chủ không đưa vào state_options: để trống cho ô hiện chữ gợi ý.
                      value={
                        info.state_options.some((option) => option.value === draft.state)
                          ? String(draft.state)
                          : ''
                      }
                      onValueChange={(value) => patchRow(index, { state: Number(value) })}
                    >
                      <SelectTrigger className="w-full" aria-label={`Trạng thái ${prefix}`}>
                        <SelectValue placeholder="Chọn trạng thái" />
                      </SelectTrigger>
                      <SelectContent>
                        {info.state_options.map((option) => (
                          <SelectItem key={option.value} value={String(option.value)}>
                            {option.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  ) : (
                    <ReadOnlyValue>
                      {info.state_options.find((option) => option.value === row.state)?.label ?? (
                        <Empty />
                      )}
                    </ReadOnlyValue>
                  )}
                </div>
                {row.qty_sample !== undefined && (
                  <div className="min-w-0">
                    <Label className="mb-1.5">Số lượng mẫu</Label>
                    <ReadOnlyValue>{formatQty(row.qty_sample)}</ReadOnlyValue>
                  </div>
                )}
                {info.has_ready_dates && (
                  <>
                    <DateField
                      label="Ngày đủ (nội bộ)"
                      ariaLabel={`Ngày đủ nội bộ ${prefix}`}
                      value={draft.ready_date_internal}
                      editable={editable}
                      onChange={(value) => patchRow(index, { ready_date_internal: value })}
                    />
                    <DateField
                      label="Ngày đủ (thuế)"
                      ariaLabel={`Ngày đủ thuế ${prefix}`}
                      value={draft.ready_date_tax}
                      editable={editable}
                      onChange={(value) => patchRow(index, { ready_date_tax: value })}
                    />
                  </>
                )}
                {info.fields.map((field) => (
                  <FieldInput
                    key={field.field_key}
                    field={field}
                    ariaLabel={`${field.label} ${prefix}`}
                    value={draft.values[field.field_key] ?? null}
                    editable={editable}
                    onChange={(value) => patchValue(index, field.field_key, value)}
                  />
                ))}
              </div>
            </section>
          )
        })}
      </div>

      {editable && approving && (
        <div className="space-y-1.5">
          <Label htmlFor="dept-approve-comment">Ý kiến khi duyệt (không bắt buộc)</Label>
          <Textarea
            id="dept-approve-comment"
            rows={2}
            maxLength={500}
            value={comment}
            onChange={(event) => setComment(event.target.value)}
          />
        </div>
      )}

      <DialogFooter>
        <Button type="button" variant="outline" disabled={pending} onClick={onCancel}>
          Đóng
        </Button>
        {editable && (
          <Button
            type="button"
            variant={approving ? 'outline' : 'default'}
            disabled={pending}
            onClick={() => void run(() => save.mutateAsync({ code: info.dept_code, rows }))}
          >
            {save.isPending && <Loader2 className="size-4 animate-spin" />}
            Lưu
          </Button>
        )}
        {editable && approving && (
          <Button type="button" disabled={pending} onClick={() => void approveWithCheck()}>
            {approve.isPending && <Loader2 className="size-4 animate-spin" />}
            Lưu và duyệt
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

/** Ô chưa ghi: trạng thái khối chưa chọn, hai ngày đủ (khi có) và mọi ô theo định nghĩa máy chủ trả. */
export function countEmptyCells(info: DeptInfo, rows: DeptRowInput[]): number {
  return rows.reduce((total, row) => {
    const blank = (value: string | null | undefined) =>
      value == null || value.trim() === '' ? 1 : 0
    const dates = info.has_ready_dates
      ? blank(row.ready_date_internal) + blank(row.ready_date_tax)
      : 0
    const fields = info.fields.reduce((sum, field) => sum + blank(row.values[field.field_key]), 0)
    return total + (row.state === 0 ? 1 : 0) + dates + fields
  }, 0)
}

function DateField({
  label,
  ariaLabel,
  value,
  editable,
  onChange,
}: {
  label: string
  ariaLabel: string
  value: string | null
  editable: boolean
  onChange: (value: string | null) => void
}) {
  return (
    <div className="min-w-0">
      <Label className="mb-1.5">{label}</Label>
      {editable ? (
        <DateCellInput
          aria-label={ariaLabel}
          value={value ?? ''}
          onChange={(next) => onChange(next || null)}
        />
      ) : (
        <ReadOnlyValue>{value ? formatDate(value) : <Empty />}</ReadOnlyValue>
      )}
    </div>
  )
}

/** Một ô theo `data_type`: 1 chữ, 2 ngày, 3 số, 4 chọn (thiết kế dữ liệu mục 4.8). */
function FieldInput({
  field,
  ariaLabel,
  value,
  editable,
  onChange,
}: {
  field: DeptField
  ariaLabel: string
  value: string | null
  editable: boolean
  onChange: (value: string | null) => void
}) {
  if (field.data_type === 2) {
    return (
      <DateField
        label={field.label}
        ariaLabel={ariaLabel}
        value={value}
        editable={editable}
        onChange={onChange}
      />
    )
  }
  const shown =
    field.data_type === 4
      ? (field.options?.find((option) => option.value === value)?.label ?? value)
      : value
  return (
    <div className="min-w-0">
      <Label className="mb-1.5">{field.label}</Label>
      {!editable ? (
        <ReadOnlyValue>{shown || <Empty />}</ReadOnlyValue>
      ) : field.data_type === 4 ? (
        <Select value={value ?? ''} onValueChange={(next) => onChange(next || null)}>
          <SelectTrigger className="w-full" aria-label={ariaLabel}>
            <SelectValue placeholder="Chọn" />
          </SelectTrigger>
          <SelectContent>
            {(field.options ?? []).map((option) => (
              <SelectItem key={option.value} value={option.value}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      ) : (
        <Input
          aria-label={ariaLabel}
          inputMode={field.data_type === 3 ? 'decimal' : undefined}
          maxLength={500}
          value={value ?? ''}
          onChange={(event) => onChange(event.target.value || null)}
        />
      )}
    </div>
  )
}
