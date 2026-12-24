import { ChevronsUpDown, Settings2 } from 'lucide-react'
import { useState } from 'react'
import { useWatch, type Control } from 'react-hook-form'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { SearchField } from '@/shared/ui/search-field'
import { cn } from '@/shared/utils/cn'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import type { AttributeTemplate } from '../api/attribute-template-api'
import { useAttributeTemplates } from '../hooks/use-attribute-templates'
import { useAttributes, useAttributeUnits } from '../hooks/use-attributes'
import { useTemplateFill } from '../hooks/use-template-fill'
import { getTemplateSummary } from '../utils/attribute-template'
import { sortByNameFit } from '../utils/name-fit'
import type { AttributeDraftMap } from '../utils/product-attribute-draft'
import { AttributeFormRow } from './attribute-form-row'

/** Ít mẫu thì nhìn là thấy, khỏi bày ô tìm. */
const SEARCH_FROM = 6

interface AttributeTemplatePickerProps {
  control: Control<CrudRecord>
  drafts: AttributeDraftMap
  onDraftsChange: (drafts: AttributeDraftMap) => void
  /** Mã đã có: mẫu không được đổi loại mã, phân loại đang lưu. */
  isExistingCode: boolean
}

/** Ô chọn mẫu có sẵn ở đầu khối Thuộc tính của mã chưa khai thuộc tính nào (duoc-CR-890, 893, 894): mẫu hợp phân loại rồi hợp tên hàng đứng trước, bấm một mẫu là điền xong. */
export function AttributeTemplatePicker({ control, drafts, onDraftsChange, isExistingCode }: AttributeTemplatePickerProps) {
  const [open, setOpen] = useState(false)
  const [keyword, setKeyword] = useState('')
  const { data: templates = [], isLoading, isError } = useAttributeTemplates()
  const { data: attributes = [] } = useAttributes({ is_active: true })
  const { data: units = [] } = useAttributeUnits()
  const { fill, pickedName } = useTemplateFill(control, attributes, drafts, onDraftsChange, isExistingCode)
  const groupName = String(useWatch({ control, name: 'item_group' }) ?? '')
  const productName = String(useWatch({ control, name: 'name' }) ?? '')
  //  Biểu mẫu vừa được làm trống (*Tạo và thêm tiếp*) thì tên mẫu cũ cũng không còn đúng.
  const shownName = Object.keys(drafts).length > 0 ? pickedName : ''
  const rank = (t: AttributeTemplate) => Number(groupName === '' || t.item_group !== groupName)
  const shown = sortByNameFit(templates.filter((t) => matchesVietnamese([t.name, t.item_group], keyword)), productName).sort((a, b) => rank(a) - rank(b))

  return (
    <AttributeFormRow isSingleLine title={<Label htmlFor="attribute-template" className="text-inherit">Mẫu có sẵn</Label>}>
      <Popover open={open} onOpenChange={(next) => { setOpen(next); setKeyword('') }}>
        <PopoverTrigger asChild>
          <Button id="attribute-template" type="button" variant="outline" className="w-full max-w-md justify-between px-3 font-normal">
            <span className={cn('truncate', !shownName && 'text-muted-foreground')}>{shownName || 'Chọn mẫu để điền nhanh…'}</span>
            <ChevronsUpDown className="text-muted-foreground" aria-hidden />
          </Button>
        </PopoverTrigger>
        <PopoverContent align="start" collisionPadding={12} className="w-(--radix-popover-trigger-width) p-0">
          {templates.length >= SEARCH_FROM && <div className="border-b p-2"><SearchField value={keyword} onChange={setKeyword} aria-label="Tìm mẫu" placeholder="Tìm mẫu…" /></div>}
          <ul aria-label="Mẫu thuộc tính" className="max-h-72 overflow-y-auto p-1">
            {shown.map((t) => (
              <li key={t.id}>
                <button type="button" className="w-full cursor-pointer rounded-md px-2.5 py-2 text-left hover:bg-muted" onClick={() => { fill(t); setOpen(false) }}>
                  <span className="block text-sm font-medium break-words">{t.name}</span>
                  <span className="line-clamp-2 text-xs text-muted-foreground">{[t.item_group, getTemplateSummary(t, attributes, units)].filter(Boolean).join(' · ')}</span>
                </button>
              </li>
            ))}
            {shown.length === 0 && (
              <li className="p-3 text-sm text-muted-foreground">
                {isLoading ? 'Đang tải…' : isError ? 'Chưa tải được mẫu, hãy tải lại trang.' : templates.length > 0 ? 'Không có mẫu nào khớp.' : 'Chưa có mẫu nào. Điền các ô thuộc tính rồi bấm Lưu thành mẫu, lần sau chọn một lần là xong.'}
              </li>
            )}
          </ul>
          {/*  Mở thẻ mới để không mất phần đang khai. */}
          <Link to={appRoutes.production.attributeTemplates} target="_blank" className="flex min-h-10 items-center gap-2 border-t px-3 text-sm text-primary hover:bg-muted">
            <Settings2 className="size-4" aria-hidden />Quản lý mẫu
          </Link>
        </PopoverContent>
      </Popover>
    </AttributeFormRow>
  )
}
