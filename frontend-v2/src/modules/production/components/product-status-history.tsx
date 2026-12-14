import { ArrowRight } from 'lucide-react'
import { useState } from 'react'

import {
  PRODUCT_STATUS_CHANGE_SOURCE_CODE,
  PRODUCT_STATUS_CHANGE_STATE,
  PRODUCT_STATUS_CHANGE_STATE_CODE,
  labelOf,
} from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { useProductStatusCatalog, useProductStatusChanges } from '../hooks/use-product-status'
import { buildStatusThreads, type StatusStep, type StatusThread } from '../utils/status-history'
import { getDecisionTone, getProductStatusTone } from '../utils/status-tone'

const STATE_TONE: Record<number, string> = {
  [PRODUCT_STATUS_CHANGE_STATE_CODE.PENDING]: 'border-amber-300 text-amber-700 dark:text-amber-400',
  [PRODUCT_STATUS_CHANGE_STATE_CODE.APPLIED]: 'border-emerald-300 text-emerald-700 dark:text-emerald-400',
  [PRODUCT_STATUS_CHANGE_STATE_CODE.REJECTED]: 'border-rose-300 text-rose-700 dark:text-rose-400',
  [PRODUCT_STATUS_CHANGE_STATE_CODE.CANCELLED]: 'border-rose-300 text-rose-700 dark:text-rose-400',
  [PRODUCT_STATUS_CHANGE_STATE_CODE.RETURNED]: 'border-amber-300 text-amber-700 dark:text-amber-400',
}

/** Động từ của dòng người gửi theo nguồn đổi: "Dego Admin · Đổi trạng thái Ngưng sử dụng". */
const SOURCE_VERB: Record<number, string> = {
  [PRODUCT_STATUS_CHANGE_SOURCE_CODE.MANUAL]: 'Đổi trạng thái',
  [PRODUCT_STATUS_CHANGE_SOURCE_CODE.CREATE]: 'Tạo mã ở trạng thái',
  [PRODUCT_STATUS_CHANGE_SOURCE_CODE.IMPORT]: 'Nạp tệp, đổi trạng thái',
}

/** Số lần cập nhật hiện sẵn; Xem thêm mở các lần trước đó. */
const COLLAPSED_THREADS = 1

export type StatusLookup = Map<number, { code: string; allow_use: boolean }>

function stepText(step: StatusStep): string {
  return step.kind === 'request' ? step.change.reason : step.change.decision_note
}

/**
 * Khối **Lịch sử trạng thái** (cột phải trang sản phẩm) — sổ `/ui` C-07. Mục mới nhất trước; một mục gồm cả các vòng Yêu cầu
 * chỉnh sửa rồi gửi lại, bước mới nhất trước. Hiện sẵn **1 lần cập nhật gần nhất với đủ mọi bước và lý do**; nút **Xem thêm**
 * ở cuối khối mở các lần cập nhật trước đó, **Thu gọn** về lại 1.
 */
export function ProductStatusHistory({ productId }: { productId: number }) {
  const { data, isLoading } = useProductStatusChanges(productId)
  const { data: catalog = [] } = useProductStatusCatalog()
  const [expanded, setExpanded] = useState(false)
  if (isLoading) return <Skeleton className="h-24 w-full" />
  if (!data?.length) return <p className="text-sm text-muted-foreground">Chưa có lần đổi trạng thái nào.</p>

  const lookup: StatusLookup = new Map(catalog.map((s) => [s.id, { code: s.code, allow_use: s.allow_use }]))
  const threads = buildStatusThreads(data)
  const older = threads.length - COLLAPSED_THREADS
  const shown = expanded ? threads : threads.slice(0, COLLAPSED_THREADS)

  return (
    <div className="space-y-3">
      <ol className="divide-y">
        {shown.map((t) => (
          <ThreadItem key={t.key} thread={t} lookup={lookup} />
        ))}
      </ol>
      {older > 0 && (
        <Button
          type="button"
          variant="ghost"
          size="sm"
          className="w-full"
          aria-expanded={expanded}
          onClick={() => setExpanded((v) => !v)}
        >
          {expanded ? 'Thu gọn' : `Xem thêm ${older} lần cập nhật trước`}
        </Button>
      )}
    </div>
  )
}

export function StatusName({
  id,
  name,
  lookup,
  muted = false,
}: {
  id: number
  name: string
  lookup: StatusLookup
  /** Tô xám: trạng thái trước lúc đổi, hoặc cả hai đầu của một lần đổi đã bị hủy bỏ (không xảy ra). */
  muted?: boolean
}) {
  const s = lookup.get(id)
  const tone = muted ? 'text-muted-foreground' : getProductStatusTone(s?.code, s?.allow_use)
  return <span className={cn('font-semibold', tone)}>{name}</span>
}

/** Lần đổi bị hủy bỏ (trưởng bộ phận hủy hoặc người gửi tự hủy) thì không xảy ra — dòng đầu tô xám cả hai đầu. */
const VOID_STATES: number[] = [PRODUCT_STATUS_CHANGE_STATE_CODE.REJECTED, PRODUCT_STATUS_CHANGE_STATE_CODE.CANCELLED]

function ThreadItem({ thread, lookup }: { thread: StatusThread; lookup: StatusLookup }) {
  const c = thread.latest
  const voided = VOID_STATES.includes(c.state)
  return (
    <li className="flex flex-col gap-1.5 py-3 text-sm first:pt-0 last:pb-0">
      <div className="flex flex-wrap items-center gap-2">
        {c.from_status_name ? (
          <>
            <StatusName id={c.from_status_id} name={c.from_status_name} lookup={lookup} muted />
            <ArrowRight className="size-3.5 text-muted-foreground" aria-hidden="true" />
          </>
        ) : null}
        <StatusName id={c.to_status_id} name={c.to_status_name} lookup={lookup} muted={voided} />
        {/*  Pill cao đúng 20px = một dòng chữ `text-sm` bên cạnh (`h-5 py-0 leading-none`), để chữ trong pill và tên trạng
             thái nằm cùng một trục giữa — pill mặc định cao 21,7px, chữ 11px lệch xuống so với chữ 14px. */}
        <Badge variant="outline" className={cn('h-5 py-0 text-[11px] leading-none', STATE_TONE[c.state])}>
          {labelOf(PRODUCT_STATUS_CHANGE_STATE, String(c.state))}
        </Badge>
      </div>
      {thread.steps.map((step) => (
        <StepBlock key={step.key} step={step} lookup={lookup} />
      ))}
    </li>
  )
}

function StepBlock({ step, lookup }: { step: StatusStep; lookup: StatusLookup }) {
  const c = step.change
  const decision = step.kind === 'decision' ? getDecisionTone(c.state) : null
  const text = stepText(step)
  return (
    <div className="text-muted-foreground">
      <p className="text-xs tabular-nums">{formatDateTime(step.at)}</p>
      {step.kind === 'request' ? (
        <p>
          {c.requested_by_name || 'Hệ thống'} · {SOURCE_VERB[c.source] ?? 'Đổi trạng thái'}{' '}
          <StatusName id={c.to_status_id} name={c.to_status_name} lookup={lookup} />
        </p>
      ) : (
        <p>
          {c.decided_by_name} đã{' '}
          <span className={cn('font-semibold', decision?.className)}>{decision?.label}</span>
          {c.state === PRODUCT_STATUS_CHANGE_STATE_CODE.CANCELLED ? ' cập nhật' : ''}
        </p>
      )}
      {text && (
        <p className="whitespace-pre-line break-words">
          {step.kind === 'request' ? 'Lý do: ' : 'Ghi chú: '}
          {text}
        </p>
      )}
    </div>
  )
}
