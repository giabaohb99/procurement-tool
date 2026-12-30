import { ChevronRight, Package, TriangleAlert, type LucideIcon } from 'lucide-react'
import { useId, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_QTY_BASIS_CODE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import { useBomFormulaChild } from '../hooks/use-bom-formula-child'
import type { BomDetail, BomLine } from '../types/bom'
import { getBomRoleStyle, isBlankDecimal } from '../utils/bom-display'
import { canOpenFormula, describeOtherSupplier } from '../utils/bom-formula-lines'
import { LABEL_WARNING_ROW, type BomLabelNotes } from '../utils/bom-label-notes'
import { sameText } from '../utils/bom-line-text'
import { componentHref } from '../utils/bom-links'
import { describeQtyPer } from '../utils/bom-qty-meaning'
import { formatDecimal } from '../utils/decimal-format'
import { BomLabelNote } from './bom-label-note'

const SUPPLIER_COLUMN = 'w-28 shrink-0 max-md:hidden'
const LOSS_COLUMN = 'w-20 shrink-0 text-right tabular-nums max-md:hidden'
const QTY_COLUMN = 'w-24 shrink-0 text-right tabular-nums md:w-32'
const CODE_LINK = 'hover:text-primary hover:underline'

/** Đường nối của cây: nét dọc chạy suốt, dòng cuối dừng ở nét ngang; nét ngang trỏ vào biểu tượng của từng dòng. */
const BRANCH =
  "relative pl-5 before:absolute before:left-2 before:top-0 before:h-full before:border-l before:border-border last:before:h-5 after:absolute after:left-2 after:top-5 after:w-3 after:border-t after:border-border md:pl-7 md:before:left-3 md:after:left-3 md:after:w-4"

interface TreeRowProps {
  icon: LucideIcon
  iconClassName: string
  /** Nút mở ruột; dòng không mở được thì để trống chỗ cho thẳng hàng. */
  opener?: ReactNode
  name: ReactNode
  /** Dòng nhỏ dưới tên: mã, vai. */
  detail: ReactNode
  supplier?: string
  loss?: string
  qty: string
  /** Lượng này tính cho bao nhiêu, chỉ khi không phải một đơn vị thành phẩm. */
  qtyPer?: string
  /** Câu nhắc nhãn lệch; có thì tô cả dòng. */
  labelNote?: string
}

/** Một dòng của cây: biểu tượng vai, tên trên mã dưới, các cột số thẳng hàng bên phải. Điện thoại gộp bên lo và hao hụt xuống dòng nhỏ. */
function TreeRow({ icon: Icon, iconClassName, opener, name, detail, supplier = '', loss = '', qty, qtyPer, labelNote }: TreeRowProps) {
  const narrowNotes = [supplier && `${supplier} lo`, loss && `hao ${loss}`].filter(Boolean).join(' · ')
  return (
    <div className={cn('relative flex items-start gap-2 rounded-md py-1.5 pr-2 text-sm', opener ? 'hover:bg-muted/60' : 'hover:bg-muted/30', labelNote && LABEL_WARNING_ROW)}>
      <span className="flex h-7 w-4 shrink-0 items-center justify-center">{opener}</span>
      <span className={cn('flex size-7 shrink-0 items-center justify-center rounded-md', iconClassName)}><Icon className="size-4" aria-hidden /></span>
      <div className="min-w-0 flex-1">
        <p className="line-clamp-2 [overflow-wrap:anywhere]">{name}</p>
        <p className="text-xs text-muted-foreground [overflow-wrap:anywhere]">{detail}</p>
        {labelNote && <BomLabelNote text={labelNote} />}
        {narrowNotes && <p className="text-xs md:hidden">{narrowNotes}</p>}
      </div>
      <span className={SUPPLIER_COLUMN}>{supplier}</span>
      <span className={LOSS_COLUMN}>{loss}</span>
      <span className={QTY_COLUMN}>
        <span className="font-medium">{qty}</span>
        {qtyPer && <span className="block text-xs text-muted-foreground">{qtyPer}</span>}
      </span>
    </div>
  )
}

function FormulaLine({ line, parent, warned, labelNote }: { line: BomLine; parent: BomDetail; warned: boolean; labelNote?: string }) {
  const { can } = usePermission()
  const [open, setOpen] = useState(false)
  const childId = useId()
  const { child, missing, isError } = useBomFormulaChild(line, parent, open)
  const canOpen = canOpenFormula(line) && can('bom', 'read') && !missing
  const { icon, className } = getBomRoleStyle(line.line_role)
  const href = componentHref(line)
  const qty = formatDecimal(line.qty)
  const per = describeQtyPer(line.qty_basis, { baseQty: parent.base_qty, baseUnitName: parent.base_unit_name })
  const isPerSingleOutput = line.qty_basis === BOM_QTY_BASIS_CODE.PER_OUTPUT && Number(parent.base_qty) === 1
  const notes = [line.line_role_label, sameText(line), missing && 'chưa có định mức phù hợp'].filter(Boolean).join(' · ')

  return (
    <li className={BRANCH}>
      <TreeRow
        icon={icon}
        iconClassName={className}
        opener={canOpen && (
          <button
            type="button"
            aria-expanded={open}
            aria-controls={open ? childId : undefined}
            aria-label={`Công thức của ${line.component_name || line.component_code}`}
            onClick={() => setOpen((v) => !v)}
            className="rounded-sm outline-none after:absolute after:inset-0 after:rounded-md focus-visible:after:ring-2 focus-visible:after:ring-ring"
          >
            <ChevronRight className={cn('size-4 text-muted-foreground transition-transform', open && 'rotate-90')} aria-hidden />
          </button>
        )}
        name={
          <>
            {line.component_name || line.component_text || line.component_code || 'Chưa có mã'}
            {warned && <TriangleAlert className="ml-1.5 inline size-3.5 text-warning" aria-label={`Dòng ${line.line_no} có cảnh báo`} />}
          </>
        }
        detail={
          <>
            {/* `z-10`: nổi trên lớp bấm phủ cả dòng của dòng ruột. */}
            {href ? <Link to={href} className={cn('relative z-10', CODE_LINK)}>{line.component_code}</Link> : line.component_code || 'Chưa có mã'}
            {child && open && <> · <Link to={appRoutes.production.bomDetail(child.id)} className={cn('relative z-10', CODE_LINK)}>{child.code}</Link></>}
            {notes && <span> · {notes}</span>}
          </>
        }
        supplier={describeOtherSupplier(line)}
        loss={isBlankDecimal(line.loss_pct) ? '' : `${formatDecimal(line.loss_pct)}%`}
        qty={qty === null ? '—' : [qty, line.unit_name].filter(Boolean).join(' ')}
        qtyPer={qty === null || isPerSingleOutput ? undefined : line.qty_basis === BOM_QTY_BASIS_CODE.PER_OUTPUT ? `cho ${per}` : `mỗi ${per}`}
        labelNote={labelNote}
      />
      {open && !missing && (
        <div id={childId}>
          {child ? <FormulaLines bom={child} /> : (
            <p className="py-1.5 pl-6 text-xs text-muted-foreground">{isError ? 'Không mở được công thức này.' : 'Đang mở…'}</p>
          )}
        </div>
      )}
    </li>
  )
}

function FormulaLines({ bom, labelNotes }: { bom: BomDetail; labelNotes?: BomLabelNotes }) {
  const warnedLineNos = new Set(bom.warnings.map((w) => w.line_no))
  if (bom.lines.length === 0) return <p className="py-1.5 pl-6 text-xs text-muted-foreground">Bản này chưa có dòng nào.</p>
  return (
    <ul className="ml-1 md:ml-4">
      {bom.lines.map((line) => <FormulaLine key={line.id} line={line} parent={bom} warned={warnedLineNos.has(line.line_no)} labelNote={labelNotes?.byLine.get(String(line.id))?.text} />)}
    </ul>
  )
}

/**
 * Dòng thành phần dạng cây (duoc-CR-920), bày theo màn BOM Browser của ERPNext: thành phẩm ở gốc, bấm ruột để mở tầng trong.
 * Lượng mỗi tầng là lượng ghi trên bản của tầng đó, không nhân dồn (nhân theo số cần làm là việc của phần tính vật tư bên dưới).
 */
export function BomFormulaView({ bom, labelNotes }: { bom: BomDetail; labelNotes?: BomLabelNotes }) {
  return (
    <div className="rounded-md border p-2 sm:px-3">
      <div className="flex gap-2 border-b pb-2 pr-2 text-xs text-muted-foreground" aria-hidden>
        <span className="flex-1 pl-1">Thành phần</span>
        <span className={SUPPLIER_COLUMN}>Bên lo</span>
        <span className={LOSS_COLUMN}>Hao hụt</span>
        <span className={QTY_COLUMN}>Lượng cần</span>
      </div>
      <div className="pt-1">
        <TreeRow
          icon={Package}
          iconClassName="bg-primary/10 text-primary"
          name={<span className="font-semibold">{bom.product_name || bom.product_code}</span>}
          detail={[bom.product_code, bom.code].filter(Boolean).join(' · ')}
          qty={`${formatDecimal(bom.base_qty) ?? '1'} ${bom.base_unit_name || 'đơn vị'}`}
        />
        <FormulaLines bom={bom} labelNotes={labelNotes} />
      </div>
    </div>
  )
}
