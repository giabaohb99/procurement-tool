import { useRef, useState } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'
import { WandSparkles } from 'lucide-react'
import { useParams } from 'react-router-dom'

import { useCrudDetail, type CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { itemMasterApi } from '../api/item-master-api'
import type { Product } from '../types/product'

interface ProductCodeFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/**
 * Ô "Mã sản phẩm" của form mã hàng (QLSX đợt đầu, CN-SX-02). Chọn **Loại mã** rồi bấm *Gợi ý mã*: hệ lấy số kế tiếp theo tiền
 * tố, hoặc tiền tố + 4 số cuối **Mã HH** với nhãn / NDT / hộp. Người khai sửa được mã gợi ý, nhưng máy chủ vẫn chặn mã sai mẫu
 * của loại.
 *
 * Lúc sửa (08/12/2026): chỉ **Quản trị hệ thống** sửa được (máy chủ báo qua `code_edit` của trang chi tiết), kể cả mã đã có
 * dữ liệu — máy chủ đổi đồng loạt mọi bảng nối về mã. Mã đã có dữ liệu thì hiện nơi đang dùng và bắt tick xác nhận trước khi
 * Lưu. Rời ô thì kiểm trùng ngay; bấm Lưu kiểm lại lần nữa (và máy chủ kiểm lần cuối).
 */
export function ProductCodeField({ control, name, disabled }: ProductCodeFieldProps) {
  const { id: routeId } = useParams()
  const productId = Number(routeId) || 0
  const { data: product } = useCrudDetail<Product>('/api/products', productId ? routeId : undefined)
  const original = product?.code ?? ''
  const editAllowed = productId === 0 || product?.code_edit?.allowed === true
  const usages = product?.code_edit?.usages ?? []
  const [confirmed, setConfirmed] = useState(false)
  //  Hàm kiểm của ô đọc qua ref (ghi ref ở chỗ bấm tick): luật đăng ký một lần, còn ô tick đổi theo người dùng.
  const confirmedRef = useRef(false)
  const { field, fieldState } = useController({
    control,
    name,
    rules: {
      required: 'Nhập mã sản phẩm',
      validate: async (value) => {
        const code = String(value ?? '').trim()
        if (!code || code === original) return true
        if (usages.length > 0 && !confirmedRef.current) return 'Tick xác nhận đổi mã đồng loạt trước khi lưu'
        const res = await itemMasterApi.checkCodeAvailable(code, productId)
        return res.available || `Mã ${code} đã có ở mã hàng khác`
      },
    },
  })
  const codeTypeId = Number(useWatch({ control, name: 'code_type_id' }) || 0)
  const hhCode = String(useWatch({ control, name: 'hh_code' }) || '')
  const [hint, setHint] = useState('')
  const [taken, setTaken] = useState('')
  const [loading, setLoading] = useState(false)
  const id = `field-${name}`

  if (disabled || !editAllowed) {
    return (
      <div className="space-y-1.5">
        <Label>Mã sản phẩm</Label>
        <ReadOnlyValue>{String(field.value ?? '')}</ReadOnlyValue>
        {!disabled && product?.code_edit?.reason && (
          <p className="text-xs text-muted-foreground">{product.code_edit.reason}</p>
        )}
      </div>
    )
  }

  const suggest = async () => {
    if (!codeTypeId || loading) return
    setLoading(true)
    try {
      const res = await itemMasterApi.suggestCode(codeTypeId, hhCode)
      if (res.code) {
        field.onChange(res.code)
        setTaken('')
        setHint(`Gợi ý theo tiền tố ${res.prefix}; sửa được nhưng phải giữ đúng mẫu của loại.`)
      } else {
        setHint(`Loại mã ${res.prefix} nhập tay, hệ không gợi ý.`)
      }
    } catch {
      setHint('')   // câu lỗi của máy chủ (vd thiếu mã HH) đã hiện qua thông báo nổi
    } finally {
      setLoading(false)
    }
  }

  const checkOnBlur = async () => {
    field.onBlur()
    const code = String(field.value ?? '').trim()
    if (!code || code === original) {
      setTaken('')
      return
    }
    try {
      const res = await itemMasterApi.checkCodeAvailable(code, productId)
      setTaken(res.available ? '' : `Mã ${code} đã có ở mã hàng khác`)
    } catch {
      setTaken('')
    }
  }

  const changed = productId > 0 && String(field.value ?? '').trim() !== original
  const error = fieldState.error?.message || taken
  const idleHint = productId
    ? 'Chỉ Quản trị sửa được. Mã mới phải chưa có ở mã hàng khác và giữ đúng tiền tố của loại mã.'
    : codeTypeId
      ? 'Bấm Gợi ý mã để lấy mã kế tiếp của loại.'
      : 'Chọn Loại mã trước để hệ gợi ý mã.'

  return (
    <div className="space-y-1.5">
      <Label htmlFor={id}>
        Mã sản phẩm <RequiredMark />
      </Label>
      <div className="flex gap-2">
        <Input
          id={id}
          maxLength={50}
          placeholder="Chọn loại mã rồi bấm Gợi ý mã"
          value={String(field.value ?? '')}
          onChange={(e) => {
            setTaken('')
            field.onChange(e.target.value.trim())
          }}
          onBlur={checkOnBlur}
          aria-invalid={!!error}
        />
        {productId === 0 && (
          <Button type="button" variant="outline" onClick={suggest} disabled={!codeTypeId || loading}>
            <WandSparkles />
            Gợi ý mã
          </Button>
        )}
      </div>
      {error ? (
        <p className="text-xs text-destructive">{error}</p>
      ) : (
        <p className="text-xs text-muted-foreground">{hint || idleHint}</p>
      )}
      {changed && usages.length > 0 && (
        <div className="space-y-2 rounded-md border border-amber-300 bg-amber-50 p-3 text-xs dark:border-amber-700/60 dark:bg-amber-950/30">
          <p>
            Mã <b>{original}</b> đang có dữ liệu ở:{' '}
            {usages.map((u) => `${u.label} (${u.count})`).join(', ')}. Lưu sẽ đổi tất cả sang mã mới.
          </p>
          <label className="flex items-center gap-2 font-medium">
            <Checkbox
              checked={confirmed}
              onCheckedChange={(v) => {
                confirmedRef.current = v === true
                setConfirmed(v === true)
              }}
            />
            Tôi xác nhận đổi mã đồng loạt
          </label>
        </div>
      )}
    </div>
  )
}
