import { AlertTriangle } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_CATEGORY, LEGAL_CATEGORY_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalNameListItem, LegalNamePatch } from '../types/legal'
import { BomOptionSelect } from './bom-option-select'
import { LEGAL_DIALOG_CONTENT, LEGAL_DIALOG_FIELD, LEGAL_DIALOG_FOOTER, LEGAL_DIALOG_HEADER } from './legal-dialog-style'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()

interface LegalNameFormDialogProps {
  /** Có `name` là SỬA, không có là THÊM (xong thì mở trang tên mới). Cha dựng hộp khi mở để state luôn mới. */
  name?: LegalNameListItem
  onClose: () => void
}

/**
 * Hộp *Thêm tên* / *Sửa tên* (phase 03 mục 3.2): tên (bắt buộc), mã (chỉ khi thêm, trống thì tự sinh), loại, hoạt chất, ghi chú.
 * Lỗi máy chủ (tên trùng sau khi bỏ dấu, mã đã có) hiện NGUYÊN VĂN. Sửa chỉ gửi ô đã đổi. Enter trong ô không lưu.
 */
export function LegalNameFormDialog({ name, onClose }: LegalNameFormDialogProps) {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { createName, updateName } = useLegalMutations()
  const [title, setTitle] = useState(name?.name ?? '')
  const [code, setCode] = useState('')
  const [category, setCategory] = useState<number>(name?.category ?? LEGAL_CATEGORY_CODE.OTHER)
  const [ingredient, setIngredient] = useState(name?.active_ingredient ?? '')
  const [note, setNote] = useState(name?.note ?? '')
  const blank = title.trim() === ''
  const renamed = Boolean(name) && title.trim() !== name?.name

  const submit = () =>
    once(async () => {
      if (blank) return void toast.error('Nhập tên pháp lý')
      try {
        if (name) {
          const patch: LegalNamePatch = {}
          if (title.trim() !== name.name) patch.name = title.trim()
          if (category !== name.category) patch.category = category
          if (ingredient.trim() !== name.active_ingredient) patch.active_ingredient = ingredient.trim()
          if (note.trim() !== name.note) patch.note = note.trim()
          if (Object.keys(patch).length > 0) await updateName.mutateAsync({ id: name.id, body: patch })
          toast.success('Đã cập nhật tên pháp lý')
          onClose()
          return
        }
        const created = await createName.mutateAsync({ name: title.trim(), code: code.trim(), category, active_ingredient: ingredient.trim(), note: note.trim() })
        toast.success('Đã tạo tên pháp lý')
        onClose()
        void navigate(appRoutes.production.legalNameDetail(created.id))
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className={LEGAL_DIALOG_CONTENT}>
        <DialogHeader className={LEGAL_DIALOG_HEADER}>
          <DialogTitle>{name ? 'Sửa tên pháp lý' : 'Thêm tên pháp lý'}</DialogTitle>
          <DialogDescription>{name ? 'Sửa tên, loại, hoạt chất và ghi chú. Mã không đổi được.' : 'Hồ sơ và giấy tờ thêm ở trang của tên sau khi tạo.'}</DialogDescription>
        </DialogHeader>
        {/* 17/12/2026 (anh Được: "form sửa này xấu quá"): ô Loại đứng một mình nửa hàng nên hộp lệch; nay Mã và Loại luôn thành một hàng hai cột
            (sửa thì Mã là ô chỉ xem), nhãn có dấu bắt buộc chuẩn, ô có chữ gợi ý, lời cảnh báo đổi tên thành khối nổi ngay dưới ô tên. */}
        <div className="grid gap-3 sm:grid-cols-2">
          <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
            <Label htmlFor="legal-name-title">Tên pháp lý<RequiredMark hint="Bắt buộc" /></Label>
            <Input id="legal-name-title" maxLength={255} placeholder="Tên ghi trên giấy đăng ký, ví dụ ROCKING 500WG" value={title} onChange={(e) => setTitle(e.target.value)} onKeyDown={blockEnter} />
            {renamed && (
              <p className="flex items-start gap-1.5 rounded-md bg-warning/15 px-2.5 py-1.5 text-xs text-foreground">
                <AlertTriangle className="mt-px size-3.5 shrink-0 text-warning" aria-hidden />
                Đổi tên sẽ đổi luôn chữ tên pháp lý của mọi mã đang gắn tên này.
              </p>
            )}
          </div>
          <div className={LEGAL_DIALOG_FIELD}>
            <Label htmlFor="legal-name-code">Mã</Label>
            {name ? (
              <ReadOnlyValue className="font-mono text-xs">{name.code}</ReadOnlyValue>
            ) : (
              <Input id="legal-name-code" maxLength={50} placeholder="Để trống thì hệ thống tự sinh" value={code} onChange={(e) => setCode(e.target.value)} onKeyDown={blockEnter} />
            )}
          </div>
          <div className={LEGAL_DIALOG_FIELD}>
            <Label>Loại</Label>
            <BomOptionSelect ariaLabel="Loại tên pháp lý" value={category} options={LEGAL_CATEGORY} onChange={setCategory} />
          </div>
          <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
            <Label htmlFor="legal-name-ingredient">Hoạt chất</Label>
            <Input id="legal-name-ingredient" maxLength={500} placeholder="Ví dụ: Abamectin 3.6% w/w" value={ingredient} onChange={(e) => setIngredient(e.target.value)} onKeyDown={blockEnter} />
          </div>
          <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
            <Label htmlFor="legal-name-note">Ghi chú</Label>
            <Textarea id="legal-name-note" maxLength={500} rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
        <DialogFooter className={LEGAL_DIALOG_FOOTER}>
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="button" disabled={blank || createName.isPending || updateName.isPending} onClick={() => void submit()}>
            {name ? 'Lưu' : 'Tạo tên'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
