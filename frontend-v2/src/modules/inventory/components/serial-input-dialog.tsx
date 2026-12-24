import { Loader2, ScanLine, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { Button } from '@/shared/ui/button'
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
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { stockSerialApi } from '../api/stock-serial-api'
import type { SerialParseInput } from '../types/stock-serial'
import {
  appendSerials,
  duplicateKeys,
  MAX_SERIALS_PER_LINE,
  scannedSerial,
  serialKey,
  SERIAL_NO_MAX,
  serialCountLabel,
  serialNotes,
  splitPastedSerials,
  withSerialInfo,
  type SerialInfoMap,
} from '../utils/serial-input'
import { SerialStockPicker, type SerialStockKey } from './serial-stock-picker'

/** Chữ dán dài nhất gửi máy chủ (08 mục 7.3: 200 KB). */
const PASTE_MAX = 200_000
/** Ngừng quét chừng này ms thì hỏi sổ seri cho các số vừa quét (một lần cho cả loạt). */
const SCAN_LOOKUP_DELAY = 600
const RANGE_HALF_NOTE = 'Gõ cả số đầu và số cuối của dải'

interface SerialInputDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  /** Tiêu đề hộp, ví dụ *Số seri của lô L01*. */
  title: string
  /** Mã hàng: có thì máy chủ cho biết seri đang ở kho nào. */
  productId?: number | null
  value: readonly string[]
  /** Câu nhắc thêm dưới lời dẫn, vd cách máy lấy lô theo seri ở dòng lấy hàng ra. */
  note?: string
  onSave: (serials: string[]) => void
  /** Ghi *đang ở …* cạnh seri đang nằm trong kho. Dòng lấy hàng ra truyền `false` (P3). Mặc định có. */
  showLocation?: boolean
  /** Dòng lấy hàng ra, người xem có `stock.read`: thêm phần chọn seri đang trong kho theo khóa dòng tồn này. */
  stock?: SerialStockKey | null
}

/**
 * Hộp nhập số seri (bao-CR-810, thiết kế 08 mục 3.6): ba cách dùng lẫn được: dán danh sách, quét mã vạch (Enter sau mỗi số), dải
 * số. Đầu hộp đếm *Đã có N seri*; seri trùng ghi *trùng*, seri đang ở kho khác ghi *đang ở …*: chỉ nhắc, vẫn lưu được. Tách chữ
 * và sinh dải do máy chủ làm (`POST /api/stock/serials/parse`); máy chủ không trả lời được thì chữ dán vẫn tách tại chỗ.
 *
 * *Lưu seri* gộp luôn chữ còn trong ô dán, ô quét, hai ô dải số (người dùng hay dán xong bấm lưu ngay). Có điều phải nói (mẩu bị
 * bỏ, dải thiếu một đầu, máy chủ báo lỗi) thì hộp ở lại cho người dùng đọc. Mẩu bị bỏ thì bấm lưu lần nữa là lưu; dải gõ dở hay bị
 * máy chủ từ chối thì còn giữ hộp tới khi sửa hoặc xóa ô dải.
 *
 * Cha chỉ dựng hộp khi mở (`open` đổi thì dựng lại), để mỗi lần mở bắt đầu từ `value`.
 */
export function SerialInputDialog({
  open,
  onOpenChange,
  title,
  productId,
  value,
  onSave,
  showLocation = true,
  stock = null,
  note,
}: SerialInputDialogProps) {
  const [serials, setSerials] = useState<string[]>(() => [...value])
  const [info, setInfo] = useState<SerialInfoMap>({})
  const [paste, setPaste] = useState('')
  const [scan, setScan] = useState('')
  const [pending, setPending] = useState<string[]>([])
  const [rangeFrom, setRangeFrom] = useState('')
  const [rangeTo, setRangeTo] = useState('')
  const [busy, setBusy] = useState(false)
  const [messages, setMessages] = useState<string[]>([])
  const product = productId || undefined

  //  Danh sách mới nhất: tách chữ phải chờ máy chủ, trong lúc đó người dùng vẫn quét, bỏ số được.
  const listRef = useRef<string[]>(serials)
  const change = (next: string[]) => {
    listRef.current = next
    setSerials(next)
  }

  /** Thêm vào danh sách, trả câu cần nói. */
  const append = (added: string[]): string[] => {
    const { serials: next, dropped } = appendSerials(listRef.current, added)
    change(next)
    return dropped > 0 ? [`Một dòng tối đa ${MAX_SERIALS_PER_LINE} seri: bỏ ${dropped} số cuối`] : []
  }

  const parse = async (body: SerialParseInput): Promise<string[]> => {
    const result = await stockSerialApi.parse({ product_id: product, ...body })
    setInfo((prev) => withSerialInfo(prev, result.items))
    return [...result.errors, ...append(result.serial_nos)]
  }

  //  Mỗi hàm `take…` gộp chữ còn trong một ô vào danh sách, trả câu cần nói; ô trống thì không làm gì.
  const takePaste = async (): Promise<string[]> => {
    if (!paste.trim()) return []
    let notes: string[]
    try {
      notes = await parse({ text: paste.slice(0, PASTE_MAX) })
    } catch {
      const parts = splitPastedSerials(paste)
      const valid = parts.filter((part) => part.length <= SERIAL_NO_MAX)
      const long = parts.length - valid.length
      notes = ['Chưa kiểm được sổ seri, đã thêm theo chữ dán', ...append(valid)]
      if (long > 0) notes.push(`Bỏ ${long} số dài quá ${SERIAL_NO_MAX} ký tự`)
    }
    setPaste('')
    return notes
  }

  const takeRange = async (): Promise<string[]> => {
    const from = rangeFrom.trim()
    const to = rangeTo.trim()
    if (!from && !to) return []
    if (!from || !to) return [RANGE_HALF_NOTE]
    try {
      const notes = await parse({ range_from: from, range_to: to })
      setRangeFrom('')
      setRangeTo('')
      return notes
    } catch (error) {
      return [extractErrorMessage(error)]
    }
  }

  const takeScan = (): string[] => {
    const { serial, error } = scannedSerial(scan)
    setScan('')
    if (!serial) return error ? [error] : []
    setPending((prev) => [...prev, serial])
    return append([serial])
  }

  const runTake = async (take: () => Promise<string[]>) => {
    setBusy(true)
    const notes = await take()
    setBusy(false)
    setMessages(notes)
    return notes
  }

  //  Bấm *Hủy* trong lúc chờ máy chủ tách chữ thì thôi, không lưu nữa.
  const aliveRef = useRef(true)
  useEffect(() => {
    aliveRef.current = true
    return () => {
      aliveRef.current = false
    }
  }, [])

  const save = async () => {
    if (paste.trim() || scan.trim() || rangeFrom.trim() || rangeTo.trim()) {
      const notes = await runTake(async () => [...takeScan(), ...(await takePaste()), ...(await takeRange())])
      if (notes.length > 0 || !aliveRef.current) return
    }
    onSave(listRef.current)
    onOpenChange(false)
  }

  //  Các số vừa quét: ngừng quét một lúc thì hỏi sổ seri một lần cho cả loạt, chỉ để biết *đang ở …*; lỗi thì thôi.
  useEffect(() => {
    if (!pending.length || !product) return
    const timer = setTimeout(() => {
      const batch = pending
      setPending([])
      stockSerialApi
        .parse({ product_id: product, text: batch.join('\n') })
        .then((result) => setInfo((prev) => withSerialInfo(prev, result.items)))
        .catch(() => undefined)
    }, SCAN_LOOKUP_DELAY)
    return () => clearTimeout(timer)
  }, [pending, product])

  const dup = duplicateKeys(serials)
  const remove = (index: number) => change(serials.filter((_, i) => i !== index))

  //  Khung cao cố định, cuộn bên trong: thêm, bớt seri không được làm dòng đang bấm đổi chỗ (A1 thử dev 22/12/2026: bấm liền hai
  //  số thì cú thứ hai trúng số khác).
  const selectedList = (
    <div className="min-w-0 space-y-1.5">
      <div className="flex h-8 items-center justify-between gap-2">
        <span className="text-sm font-medium" aria-live="polite">
          {busy && <Loader2 className="mr-1 inline size-4 animate-spin" />}
          {serialCountLabel(serials)}
        </span>
        {serials.length > 0 && (
          <Button type="button" variant="ghost" size="sm" onClick={() => change([])}>
            Xóa hết
          </Button>
        )}
      </div>
      <div className={cn('overflow-y-auto rounded-md border', stock ? 'h-40 sm:h-60' : 'h-40')}>
        {serials.length > 0 && (
          <ul className="text-sm" aria-label="Danh sách số seri">
            {serials.map((serial, index) => {
              const notes = serialNotes(serial, dup, info, showLocation)
              return (
                <li
                  key={`${index}-${serial}`}
                  className={cn('flex items-center gap-2 border-b px-2 py-1', notes.length && 'bg-warning/10')}
                >
                  <span className="w-10 shrink-0 text-right text-xs text-muted-foreground">{index + 1}</span>
                  <span className="min-w-0 flex-1 truncate font-mono" title={serial}>
                    {serial}
                  </span>
                  {notes.length > 0 && <span className="shrink-0 text-xs text-warning">{notes.join(' · ')}</span>}
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon"
                    className="size-6 text-muted-foreground"
                    aria-label={`Bỏ seri ${serial}`}
                    onClick={() => remove(index)}
                  >
                    <X className="size-3.5" />
                  </Button>
                </li>
              )
            })}
          </ul>
        )}
      </div>
    </div>
  )

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      {/*  Neo mép trên (`self-start`) thay vì canh giữa: hộp cao thêm vì câu báo thì chỉ dài xuống dưới. */}
      <DialogContent closeLabel="Đóng" className={cn('self-start sm:mt-[4vh]', stock ? 'sm:max-w-3xl' : 'sm:max-w-2xl')}>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>
            Dán danh sách, quét mã vạch hoặc gõ dải số; dùng lẫn được. Không bắt buộc, không cần khớp số lượng.
            {note && <span className="block">{note}</span>}
          </DialogDescription>
        </DialogHeader>

        {stock && (
          <div className="grid gap-4 sm:grid-cols-2">
            <SerialStockPicker
              stock={stock}
              selected={serials}
              onAdd={(added) => setMessages(append(added))}
              onRemove={(serial) => change(serials.filter((item) => serialKey(item) !== serialKey(serial)))}
            />
            {selectedList}
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-1.5">
            <Label htmlFor="serial-paste">Dán danh sách</Label>
            <Textarea
              id="serial-paste"
              rows={4}
              placeholder={'Mỗi dòng một số, ví dụ\nSN-24001\nSN-24002'}
              value={paste}
              maxLength={PASTE_MAX}
              disabled={busy}
              onChange={(event) => setPaste(event.target.value)}
            />
            <Button type="button" variant="outline" size="sm" disabled={busy || !paste.trim()} onClick={() => void runTake(takePaste)}>
              Thêm từ danh sách dán
            </Button>
          </div>
          <div className="space-y-3">
            <div className="space-y-1.5">
              <Label htmlFor="serial-scan">Quét mã vạch</Label>
              <div className="relative">
                <ScanLine className="pointer-events-none absolute top-1/2 left-2 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  id="serial-scan"
                  className="pl-8"
                  placeholder="Đặt con trỏ ở đây rồi quét"
                  autoComplete="off"
                  maxLength={SERIAL_NO_MAX + 20}
                  value={scan}
                  onChange={(event) => setScan(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key !== 'Enter') return
                    event.preventDefault()
                    setMessages(takeScan())
                  }}
                />
              </div>
            </div>
            <div className="space-y-1.5">
              <span className="text-sm font-medium">Dải số</span>
              <div className="flex items-center gap-2">
                <Input
                  aria-label="Số đầu của dải"
                  placeholder="SN-24001"
                  maxLength={SERIAL_NO_MAX}
                  disabled={busy}
                  value={rangeFrom}
                  onChange={(event) => setRangeFrom(event.target.value)}
                />
                <span className="text-muted-foreground">đến</span>
                <Input
                  aria-label="Số cuối của dải"
                  placeholder="SN-24005"
                  maxLength={SERIAL_NO_MAX}
                  disabled={busy}
                  value={rangeTo}
                  onChange={(event) => setRangeTo(event.target.value)}
                />
              </div>
              <Button type="button" variant="outline" size="sm" disabled={busy || !(rangeFrom.trim() || rangeTo.trim())} onClick={() => void runTake(takeRange)}>
                Sinh dải
              </Button>
            </div>
          </div>
        </div>

        {!stock && selectedList}

        {/*  Đứng dưới cùng: câu báo hiện ra hay mất đi không đẩy ô nào phía trên. */}
        {messages.length > 0 && (
          <ul className="space-y-0.5 text-xs text-warning" role="status">
            {messages.map((message) => (
              <li key={message}>{message}</li>
            ))}
          </ul>
        )}

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Hủy
          </Button>
          <Button
            type="button"
            disabled={busy}
            onClick={() => void save()}
          >
            Lưu seri
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
