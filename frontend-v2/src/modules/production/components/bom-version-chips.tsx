import { Star, TriangleAlert } from 'lucide-react'
import { useEffect, useRef } from 'react'

import { Button } from '@/shared/ui/button'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { BomSummary } from '../types/bom'
import { formatBomValidRange } from '../utils/bom-display'
import { bomStatusTone } from '../utils/bom-explode-rows'

/** Mã `purpose` của bản nội bộ (`BOM_PURPOSE`); mục đích khác (thuế) thì chip ghi thêm một dòng. */
const PURPOSE_INTERNAL = 1

interface BomVersionChipsProps {
  boms: BomSummary[] | undefined
  selectedId: number | null
  onSelect: (id: number) => void
  isLoading: boolean
  isError: boolean
  onRetry: () => void
}

function chipTitle(b: BomSummary): string {
  const range = formatBomValidRange(b.valid_from, b.valid_to)
  return [b.code, b.processor_name || 'Làm trong nhà', b.purpose_label, range].filter(Boolean).join(' · ')
}

function Chip({ bom, selected, onSelect }: { bom: BomSummary; selected: boolean; onSelect: () => void }) {
  const ref = useRef<HTMLButtonElement>(null)
  // Nhiều bản thì dải cuộn ngang: kéo chip đang chọn vào tầm nhìn (jsdom không có hàm này nên gọi có điều kiện).
  useEffect(() => {
    if (selected) ref.current?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' })
  }, [selected])
  const extra = [bom.purpose !== PURPOSE_INTERNAL ? bom.purpose_label : '', bom.processor_name].filter(Boolean).join(' · ')
  return (
    <button
      ref={ref}
      type="button"
      aria-pressed={selected}
      title={chipTitle(bom)}
      onClick={onSelect}
      className={cn(
        'flex min-w-40 max-w-60 shrink-0 cursor-pointer flex-col whitespace-nowrap gap-0.5 rounded-lg border bg-card px-3 py-1.5 text-left transition-colors',
        //  Điện thoại (duoc-CR-836): viên nhỏ một dòng cao 32px, không viền dày.
        'max-md:h-8 max-md:min-w-0 max-md:max-w-none max-md:flex-row max-md:items-center max-md:gap-1.5 max-md:rounded-full max-md:border-transparent max-md:bg-muted/60 max-md:px-2.5 max-md:py-0',
        'hover:bg-muted/60 focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:outline-none',
        selected && 'border-primary bg-primary/5 ring-1 ring-primary max-md:bg-primary/10 max-md:ring-0',
      )}
    >
      <span className="flex items-center gap-1.5 text-sm font-semibold max-md:text-[13px]">
        <span className="tabular-nums">Bản {bom.version_no}</span>
        {bom.is_default && (
          <span className="inline-flex items-center gap-0.5 text-xs font-medium text-primary">
            <Star className="size-3 fill-current" aria-hidden />
            <span className="max-md:sr-only">Mặc định</span>
          </span>
        )}
      </span>
      <span className="flex items-center gap-1.5 text-xs text-muted-foreground max-md:gap-1 max-md:text-[11px]">
        <span className={cn('size-2 shrink-0 rounded-full', TONE_CLASS[bomStatusTone(bom.status)], 'bg-current')} aria-hidden />
        <span className="max-md:sr-only">{bom.status_label}</span>
        <span className="tabular-nums">· {bom.line_count} dòng</span>
        {bom.unnamed_line_count > 0 && (
          <TriangleAlert className="size-3 shrink-0 text-warning" aria-label={`${bom.unnamed_line_count} dòng chưa có mã`} />
        )}
      </span>
      {extra && <span className="truncate text-xs text-muted-foreground max-md:hidden">{extra}</span>}
    </button>
  )
}

/**
 * Dải chọn bản định mức của một mã: mỗi bản một chip (số bản, trạng thái bằng chấm màu, cờ mặc định, số dòng, mục đích
 * và nơi làm khi khác thường). Nhiều bản thì cuộn ngang; bản mới nhất ở đầu. Bấm chip mở bản đó ở thẻ chi tiết bên dưới.
 */
export function BomVersionChips({ boms, selectedId, onSelect, isLoading, isError, onRetry }: BomVersionChipsProps) {
  if (isLoading) return <p className="py-2 text-sm text-muted-foreground">Đang tải các bản định mức…</p>
  if (isError) {
    return (
      <p className="py-2 text-sm text-destructive">
        Không tải được các bản định mức.{' '}
        <Button type="button" variant="link" size="sm" className="h-auto p-0" onClick={onRetry}>
          Thử lại
        </Button>
      </p>
    )
  }
  if (!boms || boms.length === 0) return <p className="py-2 text-sm text-muted-foreground">Mã này chưa có bản định mức nào.</p>
  return (
    <div role="group" aria-label="Chọn bản định mức" className="flex gap-2 overflow-x-auto pb-1 max-md:scrollbar-none max-md:gap-1.5 max-md:pb-0">
      {boms.map((b) => (
        <Chip key={b.id} bom={b} selected={b.id === selectedId} onSelect={() => onSelect(b.id)} />
      ))}
    </div>
  )
}
