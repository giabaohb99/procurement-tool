import { GitCompare } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import type { BomPick } from '../hooks/use-bom-compare-picks'

interface BomCompareBarProps {
  picks: BomPick[]
  pair: [BomPick, BomPick] | null
  onClear: () => void
}

/** Thanh *So hai bản* hiện khi đã tick ít nhất một bản ở danh sách định mức: nói rõ đã chọn gì, nút so bật khi đủ hai bản. */
export function BomCompareBar({ picks, pair, onClear }: BomCompareBarProps) {
  const navigate = useNavigate()
  if (picks.length === 0) return null
  return (
    <div className="mb-3 flex flex-wrap items-center gap-2 rounded-lg border border-primary/30 bg-primary/5 px-3 py-2 text-sm max-md:text-[13px]" role="status">
      <span className="min-w-0 flex-1 break-words">
        {pair ? <>So <b className="font-mono">{pair[0].code}</b> (cũ) với <b className="font-mono">{pair[1].code}</b> (mới)</> : <>Đã chọn <b className="font-mono">{picks[0].code}</b>. Chọn thêm một bản nữa để so.</>}
      </span>
      <Button type="button" size="sm" className="max-md:h-11" disabled={!pair} onClick={() => pair && void navigate(appRoutes.production.bomCompareOf(pair[0].id, pair[1].id))}>
        <GitCompare className="size-4" /> So hai bản
      </Button>
      <Button type="button" size="sm" variant="ghost" className="max-md:h-11" onClick={onClear}>Bỏ chọn</Button>
    </div>
  )
}
