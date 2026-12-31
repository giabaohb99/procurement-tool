import { ChevronDown, History } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { Switch } from '@/shared/ui/switch'
import { TimelineItem } from '@/shared/ui/timeline-item'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { useProductHistory } from '../hooks/use-product-history'
import type { HistoryObject, ProductHistoryEntry } from '../types/product-history'
import { formatViewDuration } from '../utils/format-view-duration'
import { ProductHistoryChangeList } from './product-history-change-list'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'

interface ProductHistoryTimelineProps {
  object: HistoryObject
  id: number
  /** Bọc trong khối gập được (khối lịch sử của bản trong tab Định mức). */
  collapsible?: boolean
  /** Lớp thêm cho khung ngoài của khối gập (chỉ khi `collapsible`): bản trong thẻ chi tiết bỏ viền để gộp chung một thẻ. */
  className?: string
  /** Truyền `can(...)` của chỗ dùng để không gọi API khi thiếu quyền; mặc định luôn gọi. */
  enabled?: boolean
}

const isNotFound = (error: unknown): boolean => (error as { response?: { status?: number } } | null)?.response?.status === 404

/** Dòng thời lượng của lượt *Xem công thức*; không có khóa thì không hiện gì (người thiếu quyền duyệt). */
function viewDurationText(entry: ProductHistoryEntry): string | null {
  if (entry.action !== 'formula_view' || entry.view_sessions === undefined) return null
  if (entry.view_sessions === 0) return 'không đo được: không có phiên đo'
  return `trình duyệt khai: hiện ${formatViewDuration(entry.view_visible_seconds)}, chủ động ${formatViewDuration(entry.view_active_seconds)}, ${entry.view_sessions} phiên`
}

function Entry({ entry, last }: { entry: ProductHistoryEntry; last: boolean }) {
  const [open, setOpen] = useState(false)
  const count = entry.changes.length
  const viewText = viewDurationText(entry)
  const isDenied = entry.action === 'formula_view_denied'
  return (
    <TimelineItem
      last={last}
      marker={<span className={cn('mt-1.5 block size-2.5 shrink-0 rounded-full bg-primary', isDenied && 'bg-destructive')} />}
    >
      <div className="flex flex-wrap items-baseline gap-x-2 text-sm">
        <span className="text-xs tabular-nums text-muted-foreground">{formatDateTime(entry.at)}</span>
        <span>{entry.by}</span>
        <span className={cn('font-medium', isDenied && 'text-destructive')}>{entry.action_label}</span>
        {viewText && <span className="text-xs text-muted-foreground">({viewText})</span>}
      </div>
      {entry.message && <p className="break-words text-sm text-muted-foreground">{entry.message}</p>}
      {count > 0 && (
        <>
          <Button
            type="button"
            variant="link"
            size="xs"
            className="h-auto p-0"
            aria-expanded={open}
            onClick={() => setOpen((v) => !v)}
          >
            {open ? 'Ẩn các ô đổi' : `Xem ${count} ô đổi`}
          </Button>
          {open && <ProductHistoryChangeList changes={entry.changes} />}
        </>
      )}
    </TimelineItem>
  )
}

function Body({ object, id, enabled }: ProductHistoryTimelineProps) {
  const { can } = usePermission()
  const [showViews, setShowViews] = useState(false)
  const query = useProductHistory(object, id, showViews ? 'all' : 'none', { enabled })

  const entries = query.data?.pages.flatMap((page) => page.items) ?? []
  const truncated = query.data?.pages.some((page) => page.truncated) ?? false

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <p className="max-w-prose text-xs text-muted-foreground">
          Chỉ có thay đổi làm trên màn hoặc qua API; nhập Excel danh mục, script nạp và việc nền không hiện ở đây.
        </p>
        <div className="flex items-center gap-2">
          <Switch id={`history-views-${object}-${id}`} checked={showViews} onCheckedChange={setShowViews} />
          <Label htmlFor={`history-views-${object}-${id}`} className="text-sm font-normal">
            Hiện lượt xem công thức
          </Label>
        </div>
      </div>

      {query.isLoading && <ProductTabMessage>Đang tải lịch sử…</ProductTabMessage>}

      {query.isError &&
        (isNotFound(query.error) ? (
          <ProductTabMessage>Bản ghi không còn, không có lịch sử để xem.</ProductTabMessage>
        ) : (
          <ProductTabMessage tone="error">
            Không tải được lịch sử thay đổi.{' '}
            <Button type="button" variant="link" size="sm" onClick={() => void query.refetch()}>
              Thử lại
            </Button>
          </ProductTabMessage>
        ))}

      {query.isSuccess && entries.length === 0 && (
        <ProductTabMessage>Chưa có thay đổi nào được ghi.</ProductTabMessage>
      )}

      {entries.length > 0 && (
        <ol className="flex flex-col">
          {entries.map((entry, index) => (
            <Entry key={entry.id} entry={entry} last={index === entries.length - 1} />
          ))}
        </ol>
      )}

      {truncated && (
        <p className="rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950 dark:text-amber-100">
          Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống
          {can('audit', 'read') && (
            <>
              {': '}
              <Link to={appRoutes.system.auditLogs} className="underline">
                mở Nhật ký nghiệp vụ
              </Link>
            </>
          )}
          .
        </p>
      )}

      {query.hasNextPage && (
        <div className="text-center">
          <Button
            type="button"
            variant="outline"
            size="sm"
            disabled={query.isFetchingNextPage}
            onClick={() => void query.fetchNextPage()}
          >
            {query.isFetchingNextPage ? 'Đang tải…' : 'Xem thêm'}
          </Button>
        </div>
      )}
    </div>
  )
}

/**
 * Khối lịch sử thu gọn sẵn: thân CHỈ dựng khi mở lần đầu nên chưa mở thì không có lượt gọi API nào
 * (khác `CollapsibleSection` luôn dựng thân và chỉ ẩn bằng CSS, tức là vẫn tải ngầm).
 */
function CollapsedHistory(props: ProductHistoryTimelineProps) {
  const [open, setOpen] = useState(false)
  return (
    <section className={cn('rounded-lg border bg-card', props.className)}>
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className="flex w-full cursor-pointer items-center gap-2 px-3 py-2.5 text-left text-sm font-semibold hover:bg-muted/50 sm:px-4"
      >
        <ChevronDown className={cn('size-4 transition-transform', !open && '-rotate-90')} aria-hidden />
        <History className="size-4 text-muted-foreground" aria-hidden />
        Lịch sử thay đổi của bản
      </button>
      {open && (
        <div className="border-t p-3 sm:p-4">
          <Body {...props} />
        </div>
      )}
    </section>
  )
}

/**
 * Dòng thời gian lịch sử thay đổi của một mã hoặc một bản định mức (duoc-CR-817 phase 04), dùng lại ở hai nơi.
 * Giao diện KHÔNG tự che thêm: backend che theo quyền người xem, ta chỉ nói đúng lý do (xem `describeHistoryChange`).
 */
export function ProductHistoryTimeline(props: ProductHistoryTimelineProps) {
  if (props.collapsible) return <CollapsedHistory {...props} />
  return (
    <ProductTabSection
      title={
        <>
          <History className="size-4" aria-hidden />
          Lịch sử thay đổi
        </>
      }
    >
      <Body {...props} />
    </ProductTabSection>
  )
}
