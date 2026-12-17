import { Link2 } from 'lucide-react'
import type { ReactNode } from 'react'

import { BOM_SUPPLIER_CODE } from '@/shared/constants/statuses'
import type { BomLine } from '../types/bom'
import { isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { ComponentCode, RoleBadge } from './bom-line-parts'
import { pinText, sameText } from '../utils/bom-line-text'

/** Mã cách tính *Theo đơn vị đầu ra* (`BOM_QTY_BASIS` = 1): cách tính thông thường nên thẻ không nhắc lại. */
const QTY_BASIS_PER_OUTPUT = 1

/**
 * Một dòng thành phần ở màn hẹp (duoc-CR-834, `DataTable.mobileCard` của bảng dòng ruột, cả trong tab Định mức lẫn trang bản `/boms/:id`).
 * Đầu thẻ: vai (biểu tượng + màu, dấu cảnh báo) và lượng đậm bên phải; dưới đó mã thành phần (liên kết sang bản ruột của mã đó) + tên;
 * dòng chip nhỏ: cách tính, bên lo, hao hụt, ghim bản / cùng ruột; ghi chú dưới cùng (nếu có). Mục trống bị bỏ. Làm gọn ở duoc-CR-836
 * (bỏ lưới nhãn / giá trị lớn). Làm lại ở duoc-CR-838: mã và tên chung một đoạn, chip chỉ hiện khi KHÁC thông thường (cách tính khác đơn vị đầu ra, bên lo không phải bên mình, hao hụt, ghim bản); thẻ khoảng 64 đến 80px.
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
  //  Mặc định thì lặng: "Theo đơn vị đầu ra" (cách tính chung đã ghi ở đầu bảng) và "Bên mình" không vẽ chip; khác thường mới nổi lên.
  const basisChip = line.qty_basis === QTY_BASIS_PER_OUTPUT ? '' : line.qty_basis_label
  const supplierOwn = line.supplied_by === BOM_SUPPLIER_CODE.OWN || line.supplied_by === BOM_SUPPLIER_CODE.UNSET
  const link = [pin, same].filter(Boolean).join(' · ')
  const loss = isBlankDecimal(line.loss_pct) ? null : <span className="tabular-nums"><BomDecimalCell value={line.loss_pct} />%</span>
  const hasChips = Boolean(basisChip || !supplierOwn || loss || link)
  return (
    <div className="space-y-1 text-sm">
      <div className="flex items-center justify-between gap-2">
        <RoleBadge line={line} warned={warned} />
        <span className="shrink-0 font-semibold tabular-nums">
          <BomDecimalCell value={line.qty} suffix={line.unit_name} />
        </span>
      </div>
      <p className="line-clamp-2 break-words text-[13px] leading-snug [overflow-wrap:anywhere]">
        <ComponentCode line={line} />
        {line.component_name && <span className="ml-1.5 text-xs text-muted-foreground">{line.component_name}</span>}
      </p>
      {hasChips && (
        <div className="flex flex-wrap gap-1">
          <Chip>{basisChip}</Chip>
          {!supplierOwn && <Chip label="Bên lo"><span className="font-semibold">{line.supplied_by_label}</span></Chip>}
          <Chip label="Hao hụt">{loss}</Chip>
          <Chip icon={<Link2 className="size-3 shrink-0 text-muted-foreground" aria-hidden />}>{link}</Chip>
        </div>
      )}
      {line.note && <p className="break-words text-xs text-muted-foreground">{line.note}</p>}
    </div>
  )
}
