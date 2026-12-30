import { X } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { MAX_LINK_PRODUCTS } from '../utils/legal-link-limits'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { useBomComponentSearch } from '../hooks/use-bom-component-search'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { LEGAL_DIALOG_CONTENT, LEGAL_DIALOG_FOOTER, LEGAL_DIALOG_HEADER } from './legal-dialog-style'

/**
 * Hộp *Gắn thêm mã* vào một tên pháp lý (phase 03 mục 3.7): có sẵn danh sách mã, gõ để tìm tại máy chủ, cuộn để tải thêm (đủ sáu loại mã), tích nhiều mã (tối đa 500) rồi
 * `PUT /api/products/legal-name`. Mã đã mang tên khác sẽ bị chuyển sang tên này (máy chủ ghi nhật ký từng mã). Gác `legal_name.write` ở nơi gọi.
 * Hộp không nằm trong `<form>`; Enter ở ô tìm không làm gì.
 */
export function LegalProductLinkDialog({ legalNameId, legalName, onClose }: { legalNameId: number; legalName: string; onClose: () => void }) {
  const once = useSingleFlight()
  const { linkProducts } = useLegalMutations()
  const [keyword, setKeyword] = useState('')
  const [picked, setPicked] = useState<Map<number, string>>(() => new Map())
  const { products, isFetching, isLoadingMore, isError, loadMore } = useBomComponentSearch(keyword, true)
  const full = picked.size >= MAX_LINK_PRODUCTS

  const toggle = (id: number, label: string, on: boolean) =>
    setPicked((prev) => {
      const next = new Map(prev)
      if (on) next.set(id, label)
      else next.delete(id)
      return next
    })

  const submit = () =>
    once(async () => {
      if (picked.size === 0) return void toast.error('Chọn ít nhất một mã')
      try {
        const result = await linkProducts.mutateAsync({ productIds: [...picked.keys()], legalNameId })
        toast.success(`Đã gắn ${result.changed} mã${result.unchanged ? `, ${result.unchanged} mã đã gắn từ trước` : ''}`)
        if (result.warning) toast.warning(result.warning)
        onClose()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className={LEGAL_DIALOG_CONTENT}>
        <DialogHeader className={LEGAL_DIALOG_HEADER}>
          <DialogTitle>Gắn thêm mã</DialogTitle>
          <DialogDescription>Gắn các mã vào tên "{legalName}". Mã đang gắn pháp lý khác vẫn giữ pháp lý đó.</DialogDescription>
        </DialogHeader>
        <Input aria-label="Tìm mã" autoFocus placeholder="Tìm mã hoặc tên…" value={keyword} onChange={(e) => setKeyword(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
        <ul
          className="max-h-56 space-y-1 overflow-y-auto rounded-md border p-2" aria-label="Kết quả tìm mã"
          onScroll={({ currentTarget: el }) => el.scrollHeight - el.scrollTop - el.clientHeight < 80 && loadMore()}
        >
          {!isFetching && !isError && products.length === 0 && <li className="py-2 text-center text-sm text-muted-foreground">Không có mã nào khớp</li>}
          {isError && <li className="py-2 text-center text-sm text-destructive">Không tìm được, thử lại</li>}
          {isFetching && <li className="py-2 text-center text-sm text-muted-foreground">Đang tải…</li>}
          {products.map((p) => {
            const label = `${p.code} · ${p.name}`
            const on = picked.has(p.id)
            return (
              <li key={p.id}>
                <label className="flex cursor-pointer items-center gap-2 rounded px-1 py-1 text-sm hover:bg-muted">
                  <Checkbox checked={on} disabled={!on && full} onCheckedChange={(v) => toggle(p.id, label, v === true)} aria-label={`Chọn ${label}`} />
                  <span className="min-w-0 break-words">{label}</span>
                </label>
              </li>
            )
          })}
          {isLoadingMore && <li className="py-2 text-center text-xs text-muted-foreground">Đang tải thêm…</li>}
        </ul>
        <div className="flex flex-wrap gap-1.5 empty:hidden" aria-label="Mã đã chọn">
          {[...picked].map(([id, label]) => (
            <span key={id} className="inline-flex items-center gap-1 rounded-full bg-muted px-2 py-0.5 text-xs">
              {label}
              <button type="button" aria-label={`Bỏ ${label}`} onClick={() => toggle(id, label, false)}><X className="size-3" /></button>
            </span>
          ))}
        </div>
        {full && <p className="text-xs text-amber-700">Đã đủ {MAX_LINK_PRODUCTS} mã, gắn xong rồi chọn tiếp.</p>}
        <DialogFooter className={LEGAL_DIALOG_FOOTER}>
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={picked.size === 0 || linkProducts.isPending} onClick={() => void submit()}>Gắn {picked.size} mã</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
