import { useState } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'

import { usePermission } from '@/core/authorization/use-permission'
import type { CrudRecord } from '@/shared/crud'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Label } from '@/shared/ui/label'
import { Switch } from '@/shared/ui/switch'
import { useStockCompanies, useStockWarehouses, useSupplierById, useSupplierSearch } from '../hooks/use-stock-catalog'
import { RefSelectField } from './ref-select-field'

/**
 * Bốn ô tự vẽ của Danh mục kho (M7, bao-CR-810) cắm vào khung CRUD qua `type: 'custom'`: kho tổng, công ty, nơi gia công
 * (ba ô chọn có nút bỏ chọn) và công tắc *dùng sổ kho sản xuất* có hộp xác nhận.
 */
interface CustomFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

function toId(value: unknown): number | null {
  const num = Number(value)
  return Number.isFinite(num) && num > 0 ? num : null
}

/** Kho tổng: chỉ chọn trong các kho có cờ *là kho tổng*, trừ chính kho đang sửa (so theo mã — ô id không nằm trong form). */
export function WarehouseParentField({ control, name, disabled }: CustomFieldProps) {
  const { field } = useController({ control, name })
  const ownCode = useWatch({ control, name: 'code' })
  const { data } = useStockWarehouses()
  const options = (data?.items ?? [])
    .filter((w) => w.is_group && w.code !== ownCode)
    .map((w) => ({ value: String(w.id), label: w.name, hint: w.code }))
  return (
    <RefSelectField
      id={name}
      label="Thuộc kho tổng"
      hint="Xem tồn theo kho tổng thì cộng mọi kho con bên dưới. Để trống nếu kho đứng riêng."
      value={toId(field.value)}
      onChange={field.onChange}
      options={options}
      placeholder="Không thuộc kho tổng nào"
      readOnly={disabled}
    />
  )
}

export function WarehouseCompanyField({ control, name, disabled }: CustomFieldProps) {
  const { can } = usePermission()
  const { field } = useController({ control, name })
  const { data } = useStockCompanies({ enabled: can('company', 'read') })
  const options = (data?.items ?? []).map((c) => ({ value: String(c.id), label: c.name, hint: c.code }))
  return (
    <RefSelectField
      id={name}
      label="Công ty"
      hint="Công ty sở hữu kho. Để trống nếu kho dùng chung nhiều công ty."
      value={toId(field.value)}
      onChange={field.onChange}
      options={options}
      placeholder="Chọn công ty"
      readOnly={disabled}
    />
  )
}

/** Nơi gia công = nhà cung cấp giữ hàng của mình. Danh mục vài trăm dòng nên tìm tại máy chủ theo tên. */
export function WarehouseSupplierField({ control, name, disabled }: CustomFieldProps) {
  const { can } = usePermission()
  const canRead = can('supplier', 'read')
  const { field } = useController({ control, name })
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const value = toId(field.value)
  const { data } = useSupplierSearch(debounced, { enabled: canRead && !disabled })
  const { data: current } = useSupplierById(value, { enabled: canRead })
  const options = (data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
  return (
    <RefSelectField
      id={name}
      label="Nơi gia công"
      hint="Chỉ khai cho kho tại nơi gia công: nhà máy gia công đang giữ hàng của mình."
      value={value}
      onChange={field.onChange}
      options={options}
      currentLabel={current?.name}
      placeholder="Chọn nhà cung cấp"
      readOnly={disabled}
      onSearchChange={setKeyword}
    />
  )
}

/**
 * Công tắc *dùng sổ kho sản xuất*. Bật phải qua hộp xác nhận: kho đã có phiếu kho xác nhận thì máy chủ không cho tắt lại
 * (`warehouse_rules.validate_warehouse`). Tắt thì không hỏi — máy chủ tự chặn khi không được tắt.
 */
export function StockLedgerSwitchField({ control, name, disabled }: CustomFieldProps) {
  const { field } = useController({ control, name })
  const checked = Boolean(field.value)

  const handleChange = async (next: boolean) => {
    if (!next) {
      field.onChange(false)
      return
    }
    const ok = await confirm({
      title: 'Bật sổ kho sản xuất',
      message:
        'Kho này sẽ lập được phiếu kho và theo dõi tồn theo sổ kho sản xuất.\n' +
        'Khi kho đã có phiếu kho được xác nhận thì không tắt lại được.',
      confirmLabel: 'Bật sổ kho',
      tone: 'default',
    })
    if (ok) field.onChange(true)
  }

  return (
    <div className="flex max-w-xl items-start justify-between gap-3 rounded-md border bg-muted/20 px-3 py-2.5">
      <div className="min-w-0 space-y-0.5">
        <Label htmlFor={name} className="cursor-pointer">
          Dùng sổ kho sản xuất
        </Label>
        <p className="text-xs text-muted-foreground">
          Chỉ kho bật cờ này mới lập được phiếu kho. Đã có phiếu kho xác nhận thì không tắt lại được.
        </p>
      </div>
      {disabled ? (
        <span className="shrink-0 text-sm font-medium">{checked ? 'Có' : 'Không'}</span>
      ) : (
        <Switch id={name} checked={checked} onCheckedChange={(next) => void handleChange(next)} />
      )}
    </div>
  )
}
