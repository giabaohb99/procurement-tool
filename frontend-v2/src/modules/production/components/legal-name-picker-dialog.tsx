import { useMemo, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalNamePicker } from '../hooks/use-legal-names'

interface LegalNamePickerDialogProps {
  productId: number
  productLabel: string
  /** Tên đang gắn (nếu có): hiện làm giá trị chọn sẵn và chọn lại đúng tên đó là không đổi gì. */
  current?: { id: number; name: string } | null
  onClose: () => void
}

/**
 * Hộp *Gắn tên* / *Đổi tên* pháp lý cho MỘT mã (phase 03 mục 3.9): mở ô là thấy sẵn mọi tên đang dùng, gõ để lọc theo tên, mã, hoạt chất; chọn xong thì
 * `PUT /api/products/legal-name`. Gắn xong chữ tên pháp lý của mã tự chép theo danh mục. Gác `legal_name.write` ở nơi gọi.
 */
export function LegalNamePickerDialog({ productId, productLabel, current, onClose }: LegalNamePickerDialogProps) {
  const once = useSingleFlight()
  const { linkProducts } = useLegalMutations()
  const [picked, setPicked] = useState<{ id: number; name: string } | null>(current ?? null)
  const { names, isLoading, isError } = useLegalNamePicker()

  const options = useMemo<SearchSelectOption[]>(() => {
    const list = names.map((n) => ({ value: String(n.id), label: n.name, hint: [n.category_label, n.record_count > 0 ? `${n.record_count} hồ sơ` : 'Chưa có hồ sơ'].filter(Boolean).join(' · '), keywords: `${n.code} ${n.active_ingredient}` }))
    return picked && !list.some((o) => o.value === String(picked.id)) ? [{ value: String(picked.id), label: picked.name }, ...list] : list
  }, [names, picked])

  const submit = () =>
    once(async () => {
      if (!picked) return void toast.error('Chọn một tên pháp lý')
      if (picked.id === current?.id) return onClose()
      try {
        const result = await linkProducts.mutateAsync({ productIds: [productId], legalNameId: picked.id })
        toast.success(result.changed ? 'Đã gắn tên pháp lý' : 'Mã đã đúng tên này')
        if (result.warning) toast.warning(result.warning)
        onClose()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{current ? 'Đổi tên pháp lý' : 'Gắn tên pháp lý'}</DialogTitle>
          <DialogDescription>{productLabel}</DialogDescription>
        </DialogHeader>
        <SearchSelect
          ariaLabel="Tên pháp lý"
          value={picked ? String(picked.id) : ''}
          options={options}
          placeholder="Chọn tên pháp lý"
          searchPlaceholder="Tìm tên, mã, hoạt chất…"
          emptyMessage={isError ? 'Chưa tải được danh sách, đóng hộp rồi mở lại' : isLoading ? 'Đang tải…' : 'Không có tên nào khớp'}
          onChange={(v) => {
            if (v === '' || v === String(picked?.id ?? '')) return
            const found = options.find((o) => o.value === v)
            if (found) setPicked({ id: Number(v), name: found.label })
          }}
        />
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={!picked || linkProducts.isPending} onClick={() => void submit()}>{current ? 'Đổi tên' : 'Gắn tên'}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
