import { useController, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { Label } from '@/shared/ui/label'
import { Switch } from '@/shared/ui/switch'
import { cn } from '@/shared/utils/cn'

interface ActiveSwitchFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
  /** Tên công tắc; mặc định *Đang dùng*. */
  label?: string
  /** Bỏ đường kẻ trên và khoảng hở của nó: dùng khi công tắc đứng cạnh nhau trong lưới hai cột. */
  plain?: boolean
  /** Bật / tắt thì chuyện gì xảy ra. */
  hint?: string
}

/** Công tắc (mặc định *Đang dùng*) của trang danh mục: một hàng trơn, không thêm khung trong khung (duoc-CR-868). */
export function ActiveSwitchField({ control, name, disabled, label = 'Đang dùng', plain, hint }: ActiveSwitchFieldProps) {
  const { field } = useController({ control, name })
  return (
    <div className={cn('flex items-center justify-between gap-4', !plain && 'border-t pt-4')}>
      <div className="min-w-0">
        <Label htmlFor={name} className="cursor-pointer">{label}</Label>
        {hint && <p className="mt-1 text-xs text-muted-foreground">{hint}</p>}
      </div>
      {disabled ? (
        <span className="shrink-0 text-sm font-medium">{field.value ? 'Có' : 'Không'}</span>
      ) : (
        <Switch id={name} className="shrink-0" checked={Boolean(field.value)} onCheckedChange={field.onChange} />
      )}
    </div>
  )
}
