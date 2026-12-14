import { useEffect, useState } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'

import { usePermission } from '@/core/authorization/use-permission'
import type { CrudRecord } from '@/shared/crud'
import { Checkbox } from '@/shared/ui/checkbox'
import { Label } from '@/shared/ui/label'
import { supplierApi } from '../api/supplier-api'

/** Chờ người dùng gõ xong mã bên ký rồi mới tra (cùng tác dụng với *rời ô*, không phải nối vào sự kiện của ô khác). */
const LOOKUP_DELAY_MS = 400

/**
 * Ô tích *Hợp đồng gia công* trên biểu mẫu hợp đồng (bao-CR-818, phase-02 mục 2).
 *
 * Giá trị trong form có BA nghĩa: `null` = người dùng CHƯA CHẠM ô (gửi `null`, máy chủ tự đặt theo cờ nơi gia công của
 * bên ký), `true` / `false` = người dùng đã tự chọn. Khi chưa chạm, ô tra mã bên ký và hiện tích sẵn nếu đó là nơi gia
 * công: chỉ là HIỂN THỊ đoán trước điều máy chủ sẽ làm, không ghi vào form. Đã chạm thì không tra nữa, không ghi đè.
 */
export function ProcessingContractField({
  control,
  name,
  disabled,
}: {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}) {
  const { field } = useController({ control, name })
  //  Máy chủ chỉ tự đặt cờ cho người có `supplier_license.write` (rà cụm 1, N2); người khác không đoán, để trống là `false`.
  const autoFlag = usePermission().can('supplier_license', 'write')
  const partyType = useWatch({ control, name: 'party_type' }) as string | undefined
  const partyCode = String(useWatch({ control, name: 'party_code' }) ?? '').trim()
  const touched = field.value === true || field.value === false
  //  Mã đã tra được là nơi gia công. Đoán chỉ có giá trị khi khớp ĐÚNG mã đang gõ, nên đổi mã là tự hết tích, khỏi xóa tay.
  const [processorCode, setProcessorCode] = useState('')
  const lookup = autoFlag && !touched && partyType === 'supplier' && Boolean(partyCode)

  useEffect(() => {
    if (!lookup) return
    let alive = true
    const timer = setTimeout(() => {
      //  `code` lọc LIKE ở máy chủ nên phải khớp đúng mã ở đây.
      supplierApi
        .list({ code: partyCode, page_size: 20 })
        .then((res) => {
          if (alive && res.items.some((s) => s.code === partyCode && Boolean(s.is_processor))) setProcessorCode(partyCode)
        })
        .catch(() => undefined)
    }, LOOKUP_DELAY_MS)
    return () => {
      alive = false
      clearTimeout(timer)
    }
  }, [lookup, partyCode])

  const checked = touched ? Boolean(field.value) : lookup && processorCode === partyCode
  return (
    <div className="space-y-1">
      <div className="flex items-center gap-2">
        <Checkbox
          id="contract-is-processing"
          checked={checked}
          disabled={disabled}
          onCheckedChange={(next) => field.onChange(next === true)}
        />
        <Label htmlFor="contract-is-processing">Hợp đồng gia công</Label>
      </div>
      <p className="text-xs text-muted-foreground">
        {!touched && autoFlag
          ? 'Để trống thì hệ thống tự tích khi bên ký là nơi gia công.'
          : 'Hợp đồng gia công được nhắc hạn sớm hơn hợp đồng thường và được kiểm khi chọn nơi gia công trên đơn.'}
      </p>
    </div>
  )
}
