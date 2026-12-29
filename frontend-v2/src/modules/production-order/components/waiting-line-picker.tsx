import { Loader2 } from 'lucide-react'
import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { getOrderPrefill } from '../api/production-order-api'
import { useWaitingLines } from '../hooks/use-production-orders'
import type { OrderPrefillLine } from '../types/production-order'
import { formatQty } from '../utils/format-qty'

const PAGE_SIZE = 100

/**
 * Hộp *Thêm từ yêu cầu đang chờ* (plan điều 67): chọn nhiều dòng một lượt, dòng Kinh doanh đề xuất đúng nơi gia công đang
 * chọn xếp trước. Dòng đã có trên đơn không hiện lại, vì một dòng yêu cầu chỉ lên một dòng trong một đơn.
 */
export function WaitingLinePicker({
  open,
  usedLineIds,
  processorId,
  onAdd,
  onClose,
}: {
  open: boolean
  usedLineIds: ReadonlySet<number>
  processorId: number | null
  onAdd: (lines: OrderPrefillLine[]) => void
  onClose: () => void
}) {
  return (
    <Dialog open={open} onOpenChange={(next) => !next && onClose()}>
      <DialogContent className="flex max-h-[85dvh] flex-col sm:max-w-3xl">
        <DialogHeader>
          <DialogTitle>Thêm từ yêu cầu đang chờ</DialogTitle>
          <DialogDescription>Chọn các dòng cần đặt; số đặt điền sẵn bằng số còn chờ, sửa được.</DialogDescription>
        </DialogHeader>
        {open && <PickerBody usedLineIds={usedLineIds} processorId={processorId} onAdd={onAdd} onClose={onClose} />}
      </DialogContent>
    </Dialog>
  )
}

function PickerBody({
  usedLineIds,
  processorId,
  onAdd,
  onClose,
}: {
  usedLineIds: ReadonlySet<number>
  processorId: number | null
  onAdd: (lines: OrderPrefillLine[]) => void
  onClose: () => void
}) {
  const [keyword, setKeyword] = useState('')
  const [picked, setPicked] = useState<ReadonlySet<number>>(new Set())
  const [adding, setAdding] = useState(false)
  const { data, isLoading, isError } = useWaitingLines({
    q: useDebouncedValue(keyword.trim(), 250) || undefined,
    page: 1,
    page_size: PAGE_SIZE,
  })
  const rows = (data?.items ?? [])
    .filter((row) => !usedLineIds.has(row.request_line_id))
    .sort((a, b) => Number(b.wish_processor_id === processorId) - Number(a.wish_processor_id === processorId))

  const toggle = (id: number) =>
    setPicked((now) => {
      const next = new Set(now)
      if (!next.delete(id)) next.add(id)
      return next
    })

  const add = async () => {
    setAdding(true)
    try {
      const prefill = await getOrderPrefill([...picked])
      onAdd(prefill.lines)
      onClose()
    } catch {
      //  Lỗi máy chủ đã được httpClient báo; giữ hộp để thử lại.
      setAdding(false)
    }
  }

  return (
    <>
      <Input
        aria-label="Tìm mã hàng hoặc số yêu cầu"
        placeholder="Tìm mã hàng hoặc số yêu cầu…"
        value={keyword}
        onChange={(event) => setKeyword(event.target.value)}
      />
      <div className="min-h-40 flex-1 overflow-y-auto rounded-md border">
        {isLoading ? (
          <Skeleton className="m-3 h-32" />
        ) : isError ? (
          <p role="alert" className="p-4 text-sm text-destructive">
            Không tải được danh sách chờ lên đơn. Đóng hộp rồi mở lại.
          </p>
        ) : rows.length === 0 ? (
          <p className="p-4 text-sm text-muted-foreground">Không còn dòng nào chờ lên đơn.</p>
        ) : (
          <ul className="divide-y">
            {rows.map((row) => (
              <li key={row.request_line_id}>
                <label className="flex cursor-pointer items-start gap-3 px-3 py-2 text-sm hover:bg-muted/50">
                  <Checkbox
                    className="mt-0.5"
                    checked={picked.has(row.request_line_id)}
                    aria-label={`${row.request_code} ${row.product_code}`}
                    onCheckedChange={() => toggle(row.request_line_id)}
                  />
                  <span className="min-w-0 flex-1">
                    <b>{row.product_code}</b> {row.product_name}
                    <span className="block text-xs text-muted-foreground">
                      {row.request_code} · còn chờ {formatQty(row.qty_remaining)} · sẵn kho {formatDate(row.need_date) || 'chưa ghi'} ·{' '}
                      {row.wish_processor_name || 'chưa đề xuất nơi gia công'}
                    </span>
                  </span>
                </label>
              </li>
            ))}
          </ul>
        )}
      </div>
      {data && data.total > PAGE_SIZE && (
        <p className="text-xs text-muted-foreground">
          Đang hiện {PAGE_SIZE} trong {formatQty(data.total)} dòng, gõ mã hàng để tìm dòng khác.
        </p>
      )}
      <DialogFooter>
        <Button type="button" variant="outline" onClick={onClose}>
          Đóng
        </Button>
        <Button type="button" disabled={picked.size === 0 || adding} onClick={() => void add()}>
          {adding && <Loader2 className="size-4 animate-spin" />}
          Thêm {picked.size > 0 ? `${picked.size} dòng` : 'vào đơn'}
        </Button>
      </DialogFooter>
    </>
  )
}
