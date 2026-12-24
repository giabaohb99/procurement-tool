import { ChevronsUpDown, RefreshCw, Settings2 } from 'lucide-react'
import { useState } from 'react'
import { useWatch, type Control } from 'react-hook-form'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { SearchField } from '@/shared/ui/search-field'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import type { AttributeTemplate } from '../api/attribute-template-api'
import { useAttributeTemplates } from '../hooks/use-attribute-templates'
import { useAttributes, useAttributeUnits } from '../hooks/use-attributes'
import { getTemplateSummary } from '../utils/attribute-template'
import { sortByNameFit } from '../utils/name-fit'
import { AttributeFormRow } from './attribute-form-row'

/** Ít mẫu thì nhìn là thấy, khỏi bày ô tìm. */
const SEARCH_FROM = 6

interface AttributeTemplatePickerProps {
  control: Control<CrudRecord>
  onPick: (template: AttributeTemplate) => void
  /** Đã có dãy ô (theo mẫu, theo phân loại hay ô hay dùng): chỉ còn nút *Đổi mẫu* nhỏ, không chiếm một hàng. */
  isCompact: boolean
}

/** Ô chọn mẫu có sẵn của mã chưa khai thuộc tính nào (duoc-CR-890, 893, 894, 895): mẫu hợp phân loại rồi hợp tên hàng đứng trước, bấm một mẫu là điền xong. */
export function AttributeTemplatePicker({ control, onPick, isCompact }: AttributeTemplatePickerProps) {
  const [open, setOpen] = useState(false)
  const [keyword, setKeyword] = useState('')
  const { data: templates = [], isLoading, isError } = useAttributeTemplates()
  const { data: attributes = [] } = useAttributes({ is_active: true })
  const { data: units = [] } = useAttributeUnits()
  const groupName = String(useWatch({ control, name: 'item_group' }) ?? '')
  const productName = String(useWatch({ control, name: 'name' }) ?? '')
  const rank = (t: AttributeTemplate) => Number(groupName === '' || t.item_group !== groupName)
  const shown = sortByNameFit(templates.filter((t) => matchesVietnamese([t.name, t.item_group], keyword)), productName).sort((a, b) => rank(a) - rank(b))

  const picker = (
    <Popover open={open} onOpenChange={(next) => { setOpen(next); setKeyword('') }}>
      <PopoverTrigger asChild>
        {isCompact ? (
          <Button type="button" variant="ghost" size="sm"><RefreshCw aria-hidden />Đổi mẫu</Button>
        ) : (
          <Button id="attribute-template" type="button" variant="outline" className="w-full max-w-md justify-between px-3 font-normal">
            <span className="truncate text-muted-foreground">Chọn mẫu để điền nhanh…</span>
            <ChevronsUpDown className="text-muted-foreground" aria-hidden />
          </Button>
        )}
      </PopoverTrigger>
      <PopoverContent align={isCompact ? 'end' : 'start'} collisionPadding={12} className={isCompact ? 'w-80 max-w-[calc(100vw-1.5rem)] p-0' : 'w-(--radix-popover-trigger-width) p-0'}>
        {templates.length >= SEARCH_FROM && <div className="border-b p-2"><SearchField value={keyword} onChange={setKeyword} aria-label="Tìm mẫu" placeholder="Tìm mẫu…" /></div>}
        <ul aria-label="Mẫu thuộc tính" className="max-h-72 overflow-y-auto p-1">
          {shown.map((t) => (
            <li key={t.id}>
              <button type="button" className="w-full cursor-pointer rounded-md px-2.5 py-2 text-left hover:bg-muted" onClick={() => { setOpen(false); onPick(t) }}>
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
  )
  if (isCompact) return picker
  return <div className="min-w-0 flex-[1_1_20rem]"><AttributeFormRow title={<Label htmlFor="attribute-template" className="text-inherit">Mẫu có sẵn</Label>}>{picker}</AttributeFormRow></div>
}
