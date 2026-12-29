import { X } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_CATEGORY_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalNamePicker } from '../hooks/use-legal-names'
import type { LegalNameListItem } from '../types/legal'
import { describeNameOption } from '../utils/legal-display'

const CREATE_LABELS = { use: 'Tạo nhanh', idle: 'Tạo nhanh pháp lý mới', input: 'Tên pháp lý mới', maxLength: 255 }

interface LegalNamePickerDialogProps {
  productId: number
  productLabel: string
  /** Các pháp lý mã đã gắn: không đưa vào ô chọn nữa. */
  attachedIds: number[]
  /** Người xem có `legal_name.create`: chân ô chọn có nút tạo nhanh pháp lý theo tên đang gõ. */
  canCreate?: boolean
  onClose: () => void
}

/**
 * Hộp *Thêm pháp lý* cho MỘT mã (duoc-CR-919): mở ô là thấy sẵn mọi pháp lý đang dùng, gõ để lọc theo tên, mã, hoạt chất, bên được dùng tên;
 * chọn nhiều cái rồi gắn một lượt (mỗi cái một lệnh `PUT /api/products/legal-name`, máy chủ gắn THÊM). Gác `legal_name.write` ở nơi gọi.
 */
export function LegalNamePickerDialog({ productId, productLabel, attachedIds, canCreate = false, onClose }: LegalNamePickerDialogProps) {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { createName, linkProducts } = useLegalMutations()
  const [pickedIds, setPickedIds] = useState<number[]>([])
  const [created, setCreated] = useState<LegalNameListItem[]>([])
  const { names: loaded, isLoading, isError } = useLegalNamePicker()
  //  Tên vừa tạo nhanh đứng sẵn ở đây, không đợi danh sách nạp lại.
  const names = useMemo(() => [...loaded, ...created.filter((c) => !loaded.some((n) => n.id === c.id))], [loaded, created])

  const options = useMemo<SearchSelectOption[]>(
    () =>
      names
        .filter((n) => !attachedIds.includes(n.id) && !pickedIds.includes(n.id))
        .map((n) => ({ value: String(n.id), label: n.name, hint: describeNameOption(n), keywords: `${n.code} ${n.active_ingredient} ${n.lessee_names}` })),
    [names, attachedIds, pickedIds],
  )
  const picked = pickedIds.flatMap((id) => names.find((n) => n.id === id) ?? [])
  const drop = (id: number) => setPickedIds((ids) => ids.filter((x) => x !== id))

  /** Gắn tuần tự: lỡ một cái lỗi thì những cái đã gắn rời khỏi danh sách, bấm lại chỉ gắn phần còn lại. Trả về đã gắn đủ chưa. */
  const attach = async (list: LegalNameListItem[]) => {
    let done = 0
    try {
      for (const name of list) {
        const result = await linkProducts.mutateAsync({ productIds: [productId], legalNameId: name.id })
        if (result.warning) toast.warning(result.warning)
        drop(name.id)
        done += 1
      }
      return true
    } catch (error) {
      toast.error(`${done > 0 ? `Đã thêm ${done} pháp lý, còn lại chưa thêm. ` : ''}${extractErrorMessage(error)}`)
      return false
    }
  }

  //  Tạo xong gắn luôn vào mã (kèm các pháp lý đang chọn dở) rồi sang trang pháp lý mới để nhập tiếp hồ sơ, giấy tờ. Gắn lỗi thì ở lại hộp, tên mới đã nằm sẵn trong danh sách chọn.
  const createQuick = (label: string) =>
    once(async () => {
      try {
        const name = await createName.mutateAsync({ name: label, category: LEGAL_CATEGORY_CODE.OTHER, active_ingredient: '', note: '' })
        setCreated((list) => [...list, name])
        setPickedIds((ids) => [...ids, name.id])
        if (!(await attach([...picked, name]))) return
        toast.success(`Đã tạo pháp lý ${name.name} và gắn vào mã`)
        onClose()
        void navigate(appRoutes.production.legalNameDetail(name.id))
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  const submit = () =>
    once(async () => {
      if (!(await attach(picked))) return
      toast.success(`Đã thêm ${picked.length} pháp lý`)
      onClose()
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Thêm pháp lý</DialogTitle>
          <DialogDescription>{productLabel}</DialogDescription>
        </DialogHeader>
        <SearchSelect
          ariaLabel="Tên pháp lý"
          value=""
          options={options}
          placeholder={picked.length > 0 ? 'Chọn thêm pháp lý' : 'Chọn pháp lý'}
          searchPlaceholder="Tìm tên, mã, hoạt chất, công ty…"
          emptyMessage={isError ? 'Chưa tải được danh sách, đóng hộp rồi mở lại' : isLoading ? 'Đang tải…' : 'Không có tên nào khớp'}
          onChange={(v) => v && setPickedIds((ids) => [...ids, Number(v)])}
          onCreate={canCreate ? (label) => void createQuick(label) : undefined}
          createLabels={CREATE_LABELS}
        />
        {picked.length > 0 && (
          <ul className="max-h-64 divide-y overflow-y-auto rounded-md border text-sm" aria-label="Pháp lý sẽ thêm">
            {picked.map((n) => (
              <li key={n.id} className="flex items-center gap-2 px-3 py-2">
                <span className="min-w-0 flex-1 [overflow-wrap:anywhere]">
                  <span className="font-medium">{n.name}</span>
                  <span className="block text-xs text-muted-foreground">{describeNameOption(n)}</span>
                </span>
                <Button type="button" variant="ghost" size="icon-sm" aria-label={`Bỏ chọn ${n.name}`} onClick={() => drop(n.id)}><X className="size-4" /></Button>
              </li>
            ))}
          </ul>
        )}
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={picked.length === 0 || createName.isPending || linkProducts.isPending} onClick={() => void submit()}>{picked.length > 1 ? `Thêm ${picked.length} pháp lý` : 'Thêm pháp lý'}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
