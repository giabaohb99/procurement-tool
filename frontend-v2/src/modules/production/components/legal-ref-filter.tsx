import type { ReactNode } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { useLegalRefNames, type LegalFilterKind } from '../hooks/use-legal-ref-names'
import { LegalRefPicker } from './legal-ref-picker'

const LABEL: Record<LegalFilterKind, string> = { brand: 'Thương hiệu', company: 'Công ty', supplier: 'Nơi gia công' }
const ANY: Record<LegalFilterKind, string> = { brand: 'Mọi thương hiệu', company: 'Mọi công ty', supplier: 'Mọi nơi gia công' }

/** Người xem chọn được loại này không: thương hiệu cần `product.read`, công ty cần `company.read`; nơi gia công đi cùng `legal_name.read`. */
function useCanPick(kind: LegalFilterKind): boolean {
  const { can } = usePermission()
  if (kind === 'brand') return can('product', 'read')
  return kind === 'company' ? can('company', 'read') : true
}

interface LegalRefFilterProps {
  kind: LegalFilterKind
  value: number | undefined
  onChange: (id: number | undefined) => void
  /** Đổi nhãn khi cùng loại dùng cho hai việc (vd *Công ty nhận hóa đơn*). */
  label?: string
  placeholder?: string
  className?: string
}

/** Ô LỌC theo thương hiệu, công ty hoặc nơi gia công (duoc-CR-915). Thiếu quyền đọc danh mục thì ẩn hẳn, khỏi hiện một ô rỗng. */
export function LegalRefFilter({ kind, value, onChange, label = LABEL[kind], placeholder = ANY[kind], className }: LegalRefFilterProps) {
  const nameOf = useLegalRefNames()
  if (!useCanPick(kind)) return null
  return (
    <div className={className}>
      <LegalRefPicker
        kind={kind}
        value={value ?? null}
        currentLabel={value === undefined ? '' : nameOf(kind, value)}
        onPick={(id) => onChange(id ?? undefined)}
        ariaLabel={label}
        placeholder={placeholder}
        size="default"
      />
    </div>
  )
}

/** Ô lọc trong tờ *Bộ lọc* điện thoại, kèm nhãn; ẩn cả nhãn khi thiếu quyền. */
export function LegalRefFilterField({ kind, label = LABEL[kind], children }: { kind: LegalFilterKind; label?: string; children: ReactNode }) {
  return useCanPick(kind) ? <QuickFilterField label={label}>{children}</QuickFilterField> : null
}
