import { confirm } from '@/shared/ui/confirm-dialog'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'

import type { PermissionOption } from '@/modules/hr/types/role'

/** Ô chọn không nhận giá trị rỗng: "Tất cả" (cờ rỗng, không giới hạn) đi bằng một khóa riêng. */
const ALL = '__all__'

/** Máy chủ cũ chưa trả `source_limit_choices`: chỉ một lựa chọn bên Sản xuất cần (plan Sản xuất điều 55). */
const FALLBACK_CHOICES: PermissionOption[] = [{ key: 'production', label: 'Chỉ phần Gia công' }]

interface RoleSourceLimitFieldProps {
  /** Cờ đang lưu của vai: rỗng là không giới hạn; nhiều nguồn cách nhau dấu phẩy. */
  value: string
  choices?: PermissionOption[]
  readOnly: boolean
  pending?: boolean
  /** Hỏi trước khi đổi sang Tất cả (vai đã có, lưu ngay). Hộp tạo vai mới tắt: chưa có ai giữ vai, chưa lưu gì. */
  confirmWiden?: boolean
  /** Mã ô, khi một trang có hai ô (hộp tạo vai và tab vai đang chọn). */
  id?: string
  onChange: (next: string) => void
}

/** Lựa chọn hiện trên ô: "Tất cả", các nguồn máy chủ trả, và giá trị đang lưu nếu lạ (giữ nguyên, không làm mất cờ). */
export function sourceLimitOptions(value: string, choices?: PermissionOption[]): PermissionOption[] {
  const list = choices?.length ? choices : FALLBACK_CHOICES
  const options = [{ key: ALL, label: 'Tất cả' }, ...list]
  if (value && !list.some((choice) => choice.key === value)) options.push({ key: value, label: `Khác (${value})` })
  return options
}

/**
 * Ô *Phạm vi công nợ và thanh toán* của vai (cờ `source_limit`, plan Sản xuất điều 52, 55): vai giới hạn nguồn chỉ thấy công
 * nợ và yêu cầu thanh toán của nguồn đó (ví dụ bên Sản xuất chỉ thấy phần Gia công). Đổi lựa chọn là lưu ngay (sang Tất cả thì
 * hỏi xác nhận trước); không chạm ô thì lượt sửa tên, mô tả không gửi cờ nên cờ đang có giữ nguyên.
 */
export function RoleSourceLimitField({
  value,
  choices,
  readOnly,
  pending,
  confirmWiden = true,
  id = 'role-source-limit',
  onChange,
}: RoleSourceLimitFieldProps) {
  const options = sourceLimitOptions(value, choices)
  const current = value || ALL
  const label = options.find((option) => option.key === current)?.label ?? 'Tất cả'

  //  Bỏ giới hạn là NỚI quyền xem tiền và lưu ngay, nên hỏi một câu nêu rõ hệ quả trước (A1 dặn 28/12).
  const choose = async (saved: string) => {
    if (saved === value) return
    if (confirmWiden && value && !saved) {
      const ok = await confirm({
        title: 'Đổi phạm vi sang Tất cả?',
        message: 'Người giữ vai này sẽ thấy mọi khoản công nợ và yêu cầu thanh toán trong phạm vi của họ, không chỉ phần đang giới hạn.',
        confirmLabel: 'Đổi sang Tất cả',
        cancelLabel: 'Bỏ qua',
      })
      if (!ok) return
    }
    onChange(saved)
  }
  return (
    <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-2 rounded-lg border bg-muted/30 px-3 py-2.5">
      <div className="min-w-0 flex-1 basis-56 space-y-0.5">
        <Label htmlFor={id}>Phạm vi công nợ và thanh toán</Label>
        <p className="text-xs text-muted-foreground">Người có thêm vai khác không giới hạn thì vẫn thấy tất cả.</p>
      </div>
      {readOnly ? (
        <ReadOnlyValue className="w-full sm:w-56">{label}</ReadOnlyValue>
      ) : (
        <Select
          value={current}
          disabled={pending}
          onValueChange={(next) => void choose(next === ALL ? '' : next)}
        >
          <SelectTrigger id={id} aria-label="Phạm vi công nợ và thanh toán" className="w-full bg-background sm:w-56">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {options.map((option) => (
              <SelectItem key={option.key} value={option.key}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
    </div>
  )
}
