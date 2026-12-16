import { Link2 } from 'lucide-react'
import type { ReactNode } from 'react'

import type { BomLine } from '../types/bom'
import { isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { ComponentCode, RoleBadge, Supplier } from './bom-line-parts'
import { pinText, sameText } from '../utils/bom-line-text'

/**
 * Một dòng thành phần ở màn hẹp (duoc-CR-834, `DataTable.mobileCard` của bảng dòng ruột, cả trong tab Định mức lẫn trang bản `/boms/:id`).
 * Đầu thẻ: vai (biểu tượng + màu, dấu cảnh báo) và lượng đậm bên phải; dưới đó mã thành phần (liên kết sang bản ruột của mã đó) + tên;
 * dòng chip nhỏ: cách tính, bên lo, hao hụt, ghim bản / cùng ruột; ghi chú dưới cùng (nếu có). Mục trống bị bỏ. Làm gọn ở duoc-CR-836
 * (bỏ lưới nhãn / giá trị lớn, thẻ cao khoảng 72 đến 88px).
 */
/** Chip nhỏ của thẻ dòng: nhãn đủ rõ + giá trị; trống thì không vẽ. */
function Chip({ label, children, icon }: { label?: string; children: ReactNode; icon?: ReactNode }) {
  if (children === null || children === undefined || children === false || children === '') return null
  return (
    <span className="inline-flex max-w-full items-center gap-1 rounded-full bg-muted/70 px-2 py-0.5 text-[11px] leading-4 [overflow-wrap:anywhere]">
      {icon}
      {label && <span className="text-foreground/70">{label}</span>}
      <span>{children}</span>
    </span>
  )
}

export function BomLineCard({ line, warned }: { line: BomLine; warned: boolean }) {
  const pin = pinText(line)
  const same = sameText(line)
  return (
    <div className="space-y-1.5 text-sm">
      <div className="flex items-center justify-between gap-2">
        <RoleBadge line={line} warned={warned} />
        <span className="shrink-0 font-semibold tabular-nums">
          <BomDecimalCell value={line.qty} suffix={line.unit_name} />
        </span>
      </div>
      <div className="break-words text-[13px] leading-snug [overflow-wrap:anywhere]">
        <ComponentCode line={line} />
        {line.component_name && <p className="line-clamp-2 text-xs text-muted-foreground">{line.component_name}</p>}
      </div>
      <div className="flex flex-wrap gap-1">
        <Chip>{line.qty_basis_label}</Chip>
        <Chip label="Bên lo"><Supplier line={line} /></Chip>
        <Chip label="Hao hụt">{isBlankDecimal(line.loss_pct) ? null : <span className="tabular-nums"><BomDecimalCell value={line.loss_pct} />%</span>}</Chip>
        <Chip icon={<Link2 className="size-3 shrink-0 text-muted-foreground" aria-hidden />}>{[pin, same].filter(Boolean).join(' · ')}</Chip>
      </div>
      {line.note && <p className="break-words text-xs text-muted-foreground">{line.note}</p>}
    </div>
  )
}
