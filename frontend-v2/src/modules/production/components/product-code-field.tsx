import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import type { CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { checkProductCode, suggestProductCode, type ProductCodeCheck } from '../api/product-code-api'
import { duplicateCodeMessage, getProductCodeFormatError, normalizeProductCode, PRODUCT_CODE_MAX_LENGTH } from '../utils/product-code'

//  Khóa riêng của đúng một hook trong tệp này, không ai làm mới từ ngoài (luật `naming.md`, ngoại lệ khóa cục bộ).
const productCodeSuggestionKey = (itemGroup: string, itemRole: string) =>
  ['production', 'product-code-suggestion', itemGroup, itemRole] as const

const CREATE_HINT = 'Máy tự viết hoa và bỏ khoảng trắng. Mã hàng không sửa được sau khi tạo.'
const EDIT_HINT = 'Mã hàng là định danh duy nhất (SKU). Không thể sửa sau khi tạo để tránh vỡ liên kết chứng từ.'

interface ProductCodeFieldProps {
  control: Control<CrudRecord>
  name: string
  /** Chỉ xem: trang chi tiết (mã đã tạo) hoặc người thiếu quyền. */
  disabled: boolean
}

/**
 * Ô Mã hàng của trang Thêm sản phẩm (bao-CR-810, biên bản 21/12/2026 N2 + N3).
 *
 * - Gõ tới đâu viết hoa, bỏ khoảng trắng tới đó (máy chủ chuẩn hóa lại, là chốt thật).
 * - Rời ô thì hỏi máy chủ mã đã có chưa; lúc bấm Tạo cũng kiểm lại (luật `validate`). Trùng thì báo ngay dưới ô, nói rõ mã có
 *   sẵn kèm tên và liên kết mở mã đó ở thẻ mới (giữ nguyên chữ đang gõ ở thẻ này).
 * - Gợi ý mã kế tiếp theo Phân loại hàng / Loại mã đang chọn khi máy suy ra được tiền tố; không suy ra được thì không hiện gì.
 */
export function ProductCodeField({ control, name, disabled }: ProductCodeFieldProps) {
  const [duplicate, setDuplicate] = useState<ProductCodeCheck | null>(null)
  //  Kết quả kiểm theo mã, sống cùng trang: rời ô rồi bấm Tạo không hỏi máy chủ hai lần cho cùng một mã.
  const [checked] = useState(() => new Map<string, ProductCodeCheck>())
  const itemGroup = String(useWatch({ control, name: 'item_group' }) ?? '')
  const itemRole = String(useWatch({ control, name: 'item_role' }) ?? '')

  async function lookup(code: string): Promise<ProductCodeCheck | null> {
    const cached = checked.get(code)
    if (cached) return cached
    try {
      const result = await checkProductCode(code)
      checked.set(code, result)
      return result
    } catch {
      //  Mất mạng hay máy chủ bận thì không chặn ở đây: máy chủ vẫn chặn trùng khi tạo.
      return null
    }
  }

  const { field, fieldState } = useController({
    control,
    name,
    rules: disabled
      ? undefined
      : {
          required: 'Mã hàng là bắt buộc',
          maxLength: { value: PRODUCT_CODE_MAX_LENGTH, message: `Mã hàng tối đa ${PRODUCT_CODE_MAX_LENGTH} ký tự` },
          validate: async (value) => {
            const code = normalizeProductCode(String(value ?? ''))
            if (!code) return true
            const formatError = getProductCodeFormatError(code)
            if (formatError) return formatError
            const result = await lookup(code)
            setDuplicate(result?.exists ? result : null)
            return result?.exists ? duplicateCodeMessage(result) : true
          },
        },
  })
  const value = String(field.value ?? '')

  const suggestion = useQuery({
    queryKey: productCodeSuggestionKey(itemGroup, itemRole),
    queryFn: () => suggestProductCode({ itemGroup, itemRole }),
    enabled: !disabled && Boolean(itemGroup || itemRole),
    staleTime: 30 * 1000,
  })

  if (disabled) {
    return (
      <div className="space-y-1.5">
        <div className="flex min-h-5 items-center">
          <Label htmlFor={name}>Mã hàng</Label>
        </div>
        <ReadOnlyValue>{value}</ReadOnlyValue>
        <p className="text-xs text-muted-foreground">{EDIT_HINT}</p>
      </div>
    )
  }

  //  Câu trùng còn hiệu lực khi ô vẫn đúng mã đã kiểm; gõ khác đi thì câu cũ tự tắt.
  const shownDuplicate = duplicate && duplicate.code === value ? duplicate : null
  //  Ký tự lạ báo ngay lúc gõ, không đợi bấm Tạo.
  const formatError = getProductCodeFormatError(value)
  const errorMessage = formatError || (fieldState.error?.message ?? (shownDuplicate ? duplicateCodeMessage(shownDuplicate) : ''))
  const suggested = suggestion.data?.code ?? ''

  return (
    <div className="space-y-1.5">
      <div className="flex min-h-5 items-center">
        <Label htmlFor={name}>
          Mã hàng
          <RequiredMark hint="Bắt buộc" />
        </Label>
      </div>
      <Input
        id={name}
        //  Gắn ô cho react-hook-form (để nhảy con trỏ về ô sai) qua hàm gọi lại, không đọc `field.ref` lúc vẽ.
        ref={(element) => field.ref(element)}
        name={name}
        value={value}
        maxLength={PRODUCT_CODE_MAX_LENGTH}
        placeholder={suggested ? `VD: ${suggested}` : 'VD: NAP0190'}
        aria-invalid={Boolean(errorMessage)}
        autoComplete="off"
        onChange={(event) => field.onChange(normalizeProductCode(event.target.value))}
        onBlur={() => {
          field.onBlur()
          if (!value || formatError) return
          void lookup(value).then((result) => setDuplicate(result?.exists ? result : null))
        }}
      />
      {suggested && suggested !== value && (
        <p className="flex flex-wrap items-center gap-x-2 text-xs text-muted-foreground">
          <span>
            Gợi ý mã kế tiếp: <span className="font-semibold text-foreground">{suggested}</span>
          </span>
          <Button
            type="button"
            variant="link"
            size="sm"
            className="h-auto p-0 text-xs"
            onClick={() => field.onChange(suggested)}
          >
            Dùng mã này
          </Button>
        </p>
      )}
      <p className="text-xs text-muted-foreground">{CREATE_HINT}</p>
      {errorMessage && (
        <p className="text-xs text-destructive" role="alert">
          {errorMessage}
          {shownDuplicate?.product_id ? (
            <>
              {'. '}
              <Link
                to={appRoutes.production.productDetail(shownDuplicate.product_id)}
                target="_blank"
                rel="noreferrer"
                className="font-medium underline"
              >
                Mở mã này
              </Link>
            </>
          ) : null}
        </p>
      )}
    </div>
  )
}
