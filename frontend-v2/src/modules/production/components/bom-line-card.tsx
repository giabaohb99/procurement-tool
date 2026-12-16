import { Link2 } from 'lucide-react'

import type { BomLine } from '../types/bom'
import { isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { ComponentCode, RoleBadge, Supplier } from './bom-line-parts'
import { pinText, sameText } from '../utils/bom-line-text'
import { CardField, CardFields } from './product-card-fields'

/**
 * Một dòng thành phần ở màn hẹp (duoc-CR-834, `DataTable.mobileCard` của bảng dòng ruột, cả trong tab Định mức lẫn trang bản `/boms/:id`).
 * Đầu thẻ: vai (biểu tượng + màu, dấu cảnh báo) và lượng đậm bên phải; dưới đó mã thành phần (liên kết sang bản ruột của mã đó) + tên;
 * thân: lưới cách tính / hao hụt / bên lo; chân: ghim bản, cùng ruột, ghi chú (nếu có). Mục trống bị bỏ.
 */
export function BomLineCard({ line, warned }: { line: BomLine; warned: boolean }) {
  const pin = pinText(line)
  const same = sameText(line)
  return (
    <div className="space-y-2 text-sm">
      <div className="flex items-center justify-between gap-2">
        <RoleBadge line={line} warned={warned} />
        <span className="shrink-0 font-semibold tabular-nums">
          <BomDecimalCell value={line.qty} suffix={line.unit_name} />
        </span>
      </div>
      <div className="break-words [overflow-wrap:anywhere]">
        <ComponentCode line={line} />
        {line.component_name && <p className="text-xs text-muted-foreground">{line.component_name}</p>}
      </div>
      <CardFields className="rounded-md bg-muted/40 p-2.5">
        <CardField label="Cách tính">{line.qty_basis_label}</CardField>
        <CardField label="Bên lo"><Supplier line={line} /></CardField>
        <CardField label="Hao hụt" numeric>{isBlankDecimal(line.loss_pct) ? null : <><BomDecimalCell value={line.loss_pct} />%</>}</CardField>
      </CardFields>
      {(pin || same) && (
        <p className="flex items-start gap-1.5 text-xs text-muted-foreground">
          <Link2 className="mt-0.5 size-3.5 shrink-0" aria-hidden />
          <span className="min-w-0 break-words">{[pin, same].filter(Boolean).join(' · ')}</span>
        </p>
      )}
      {line.note && <p className="break-words text-xs text-muted-foreground">{line.note}</p>}
    </div>
  )
}
