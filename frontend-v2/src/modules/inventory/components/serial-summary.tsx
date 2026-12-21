import { useState } from 'react'

import { Button } from '@/shared/ui/button'

/** Số seri hiện sẵn trước khi bấm *Xem hết*. */
const PREVIEW = 5

/**
 * Xem số seri của một lần nhận hay một dòng phiếu (bao-CR-810, thiết kế 08 mục 3.6): *Seri (12): SN-1, SN-2 …*, bấm *Xem hết*
 * mới bày cả danh sách. Không có seri thì không hiện gì.
 */
export function SerialSummary({ serials, label = 'Seri' }: { serials?: readonly string[] | null; label?: string }) {
  const [all, setAll] = useState(false)
  if (!serials?.length) return null
  const shown = all ? serials : serials.slice(0, PREVIEW)
  const rest = serials.length - shown.length
  return (
    <span className="inline-flex flex-wrap items-baseline gap-x-1">
      <span>{`${label} (${serials.length}):`}</span>{' '}
      <span className="font-mono break-all text-foreground">
        {shown.join(', ')}
        {rest > 0 && ' …'}
      </span>
      {serials.length > PREVIEW && (
        <Button type="button" variant="link" size="sm" className="h-auto p-0 text-xs" onClick={() => setAll(!all)}>
          {all ? 'Thu gọn' : `Xem hết ${serials.length} seri`}
        </Button>
      )}
    </span>
  )
}
