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
import { Textarea } from '@/shared/ui/textarea'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalNameListItem, LegalNamePatch } from '../types/legal'
import { BomOptionSelect } from './bom-option-select'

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
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{name ? 'Sửa tên pháp lý' : 'Thêm tên pháp lý'}</DialogTitle>
          <DialogDescription>
            {name ? 'Đổi tên sẽ đổi luôn chữ tên pháp lý của mọi mã đang gắn tên này.' : 'Hồ sơ và giấy tờ thêm ở trang của tên sau khi tạo.'}
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="space-y-1 sm:col-span-2">
            <Label htmlFor="legal-name-title">Tên pháp lý *</Label>
            <Input id="legal-name-title" maxLength={255} value={title} onChange={(e) => setTitle(e.target.value)} onKeyDown={blockEnter} />
          </div>
          {!name && (
            <div className="space-y-1">
              <Label htmlFor="legal-name-code">Mã (trống = tự sinh)</Label>
              <Input id="legal-name-code" maxLength={50} value={code} onChange={(e) => setCode(e.target.value)} onKeyDown={blockEnter} />
            </div>
          )}
          <div className="space-y-1">
            <Label>Loại</Label>
            <BomOptionSelect ariaLabel="Loại tên pháp lý" value={category} options={LEGAL_CATEGORY} className="h-9" onChange={setCategory} />
          </div>
          <div className="space-y-1 sm:col-span-2">
            <Label htmlFor="legal-name-ingredient">Hoạt chất</Label>
            <Input id="legal-name-ingredient" maxLength={500} value={ingredient} onChange={(e) => setIngredient(e.target.value)} onKeyDown={blockEnter} />
          </div>
          <div className="space-y-1 sm:col-span-2">
            <Label htmlFor="legal-name-note">Ghi chú</Label>
            <Textarea id="legal-name-note" maxLength={500} rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
        <DialogFooter>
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
