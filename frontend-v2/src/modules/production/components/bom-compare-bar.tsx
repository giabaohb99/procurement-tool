import { GitCompare, X } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import type { BomPick } from '../hooks/use-bom-compare-picks'

interface BomCompareBarProps {
  picks: BomPick[]
  pair: [BomPick, BomPick] | null
  onClear: () => void
}

/**
 * Thanh NỔI ở đáy màn khi đã tick ít nhất một bản để so (duoc-CR-897, anh Được: thay cho dải nằm trên bảng, tick một cái là cả bảng
 * tụt xuống). Cùng kiểu với thanh cấp quyền hàng loạt của Quyền kết nối. Đặt SAU bảng: khối đệm giữ chỗ để cuộn hết trang thì thanh
 * không đè dòng cuối.
 */
export function BomCompareBar({ picks, pair, onClear }: BomCompareBarProps) {
  const navigate = useNavigate()
  if (picks.length === 0) return null
  return (
    <>
      <div className="h-14 shrink-0" aria-hidden />
      <div
        role="region"
        aria-label="So hai bản định mức"
        className="fixed inset-x-3 bottom-4 z-40 mx-auto flex max-w-4xl flex-wrap items-center gap-x-3 gap-y-2 rounded-xl border bg-background px-3 py-2.5 text-sm shadow-lg md:inset-x-auto md:left-1/2 md:w-max md:-translate-x-1/2"
      >
        <span className="flex h-7 items-center rounded-full bg-primary px-2.5 font-semibold text-primary-foreground tabular-nums">{picks.length}/2</span>
        <span className="min-w-0 break-words" role="status">
          {pair ? (
            <><b className="font-mono">{pair[0].code}</b> (cũ) với <b className="font-mono">{pair[1].code}</b> (mới)</>
          ) : (
            <><b className="font-mono">{picks[0].code}</b> · tick thêm một bản nữa để so</>
          )}
        </span>
        <div className="ml-auto flex items-center gap-2">
          <Button type="button" size="sm" variant="ghost" className="text-muted-foreground" onClick={onClear}>
            <X /> Bỏ chọn
          </Button>
          <Button type="button" size="sm" disabled={!pair} onClick={() => pair && void navigate(appRoutes.production.bomCompareOf(pair[0].id, pair[1].id))}>
            <GitCompare /> So hai bản
          </Button>
        </div>
      </div>
    </>
  )
}
