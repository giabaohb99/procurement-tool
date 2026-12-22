import { Loader2, ScanLine, X } from 'lucide-react'
import { useEffect, useState } from 'react'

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
  withSerialInfo,
  type SerialInfoMap,
} from '../utils/serial-input'
import { SerialStockPicker, type SerialStockKey } from './serial-stock-picker'

/** Chữ dán dài nhất gửi máy chủ (08 mục 7.3: 200 KB). */
const PASTE_MAX = 200_000
/** Ngừng quét chừng này ms thì hỏi sổ seri cho các số vừa quét (một lần cho cả loạt). */
const SCAN_LOOKUP_DELAY = 600

interface SerialInputDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  /** Tiêu đề hộp, ví dụ *Số seri của lô L01*. */
  title: string
  /** Mã hàng: có thì máy chủ cho biết seri đang ở kho nào. */
  productId?: number | null
  value: readonly string[]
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

  const add = (added: string[], notes: string[] = []) => {
    const { serials: next, dropped } = appendSerials(serials, added)
    setSerials(next)
    setMessages(dropped > 0 ? [...notes, `Một dòng tối đa ${MAX_SERIALS_PER_LINE} seri: bỏ ${dropped} số cuối`] : notes)
  }

  const runParse = async (body: SerialParseInput, fallback?: () => string[]) => {
    setBusy(true)
    try {
      const result = await stockSerialApi.parse({ product_id: product, ...body })
      setInfo((prev) => withSerialInfo(prev, result.items))
      add(result.serial_nos, result.errors)
      return true
    } catch (error) {
      if (fallback) {
        add(fallback(), ['Chưa kiểm được sổ seri, đã thêm theo chữ dán'])
        return true
      }
      setMessages([extractErrorMessage(error)])
      return false
    } finally {
      setBusy(false)
    }
  }

  const addPaste = async () => {
    const text = paste.slice(0, PASTE_MAX)
    if (!text.trim()) return
    const ok = await runParse({ text }, () =>
      text
        .split(/[\s,;]+/)
        .map((s) => s.trim())
        .filter((s) => s && s.length <= SERIAL_NO_MAX),
    )
    if (ok) setPaste('')
  }

  const addRange = async () => {
    if (!rangeFrom.trim() || !rangeTo.trim()) {
      setMessages(['Gõ cả số đầu và số cuối của dải'])
      return
    }
    if (await runParse({ range_from: rangeFrom.trim(), range_to: rangeTo.trim() })) {
      setRangeFrom('')
      setRangeTo('')
    }
  }

  const addScan = () => {
    const { serial, error } = scannedSerial(scan)
    setScan('')
    if (error) setMessages([error])
    if (!serial) return
    add([serial])
    setPending((prev) => [...prev, serial])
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
  const remove = (index: number) => setSerials((prev) => prev.filter((_, i) => i !== index))

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>
            Dán danh sách, quét mã vạch hoặc gõ dải số; dùng lẫn được. Không bắt buộc, không cần khớp số lượng.
          </DialogDescription>
        </DialogHeader>

        {stock && (
          <SerialStockPicker
            stock={stock}
            selected={serials}
            onAdd={(added) => add(added)}
            onRemove={(serial) => setSerials((prev) => prev.filter((item) => serialKey(item) !== serialKey(serial)))}
          />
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
              onChange={(event) => setPaste(event.target.value)}
            />
            <Button type="button" variant="outline" size="sm" disabled={busy || !paste.trim()} onClick={addPaste}>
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
                    addScan()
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
                  value={rangeFrom}
                  onChange={(event) => setRangeFrom(event.target.value)}
                />
                <span className="text-muted-foreground">đến</span>
                <Input
                  aria-label="Số cuối của dải"
                  placeholder="SN-24005"
                  maxLength={SERIAL_NO_MAX}
                  value={rangeTo}
                  onChange={(event) => setRangeTo(event.target.value)}
                />
              </div>
              <Button type="button" variant="outline" size="sm" disabled={busy} onClick={addRange}>
                Sinh dải
              </Button>
            </div>
          </div>
        </div>

        {messages.length > 0 && (
          <ul className="space-y-0.5 text-xs text-warning" role="status">
            {messages.map((message) => (
              <li key={message}>{message}</li>
            ))}
          </ul>
        )}

        <div className="space-y-1.5">
          <div className="flex items-center justify-between gap-2">
            <span className="text-sm font-medium" aria-live="polite">
              {busy && <Loader2 className="mr-1 inline size-4 animate-spin" />}
              {serialCountLabel(serials)}
            </span>
            {serials.length > 0 && (
              <Button type="button" variant="ghost" size="sm" onClick={() => setSerials([])}>
                Xóa hết
              </Button>
            )}
          </div>
          {serials.length > 0 && (
            <ul className="max-h-60 overflow-y-auto rounded-md border text-sm" aria-label="Danh sách số seri">
              {serials.map((serial, index) => {
                const notes = serialNotes(serial, dup, info, showLocation)
                return (
                  <li
                    key={`${index}-${serial}`}
                    className={cn('flex items-center gap-2 border-b px-2 py-1 last:border-b-0', notes.length && 'bg-warning/10')}
                  >
                    <span className="w-10 shrink-0 text-right text-xs text-muted-foreground">{index + 1}</span>
                    <span className="min-w-0 flex-1 truncate font-mono">{serial}</span>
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

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Hủy
          </Button>
          <Button
            type="button"
            disabled={busy}
            onClick={() => {
              onSave(serials)
              onOpenChange(false)
            }}
          >
            Lưu seri
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
