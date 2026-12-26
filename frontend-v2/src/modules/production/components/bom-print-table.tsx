import type { BomPrintData } from '../types/bom-print'
import { explodeRoleLabels, supplierLabel } from '../utils/bom-explode-rows'
import { describeQtyUnit } from '../utils/bom-qty-meaning'
import { formatDecimal } from '../utils/decimal-format'

const TH = 'border border-slate-500 bg-slate-100 px-1.5 py-1 text-left font-semibold'
const TD = 'border border-slate-400 px-1.5 py-0.5 align-top'
const NUM = 'text-right tabular-nums'
/** Màn hình điện thoại: bảng không bị ép hẹp từng chữ một, có bề rộng tối thiểu và cuộn ngang trong khung. Không áp khi in. */
const TABLE = 'w-full border-collapse [@media_screen_and_(max-width:767px)]:min-w-[36rem]'

/** Mã dài hơn chừng này thì cho xuống dòng, khỏi đẩy bảng tràn khổ giấy. */
const ONE_LINE_CODE = 16

function ComponentCode({ code }: { code: string }) {
  if (!code) return <i className="whitespace-nowrap">Chưa có mã</i>
  return <span className={code.length <= ONE_LINE_CODE ? 'font-mono whitespace-nowrap' : 'font-mono break-all'}>{code}</span>
}

/** Bảng dòng của phiếu in: một tầng (dòng của bản, cột hao hụt tùy chọn) hoặc mọi tầng (kết quả bung kèm tầng và mã cha). Không có cột giá. */
export function BomPrintTable({ data, showLoss }: { data: BomPrintData; showLoss: boolean }) {
  if (data.mode === 'all') {
    return (
      <table className={TABLE}>
        <thead><tr>{['Tầng', 'Mã cha', 'Mã thành phần', 'Thành phần', 'Vai', 'Lượng', 'Đơn vị', 'Bên lo'].map((h) => <th key={h} className={TH}>{h}</th>)}</tr></thead>
        <tbody>
          {data.lines.map((l, i) => (
            <tr key={`${l.level}-${l.parent_product_code}-${l.component_code || l.component_text}-${i}`}>
              <td className={`${TD} ${NUM}`}>{l.level}</td>
              <td className={`${TD} font-mono`}>{l.parent_product_code}</td>
              <td className={TD}><ComponentCode code={l.component_code} /></td>
              <td className={TD}>{l.component_name || l.component_text}</td>
              <td className={TD}>{explodeRoleLabels(l.line_roles)}</td>
              <td className={`${TD} ${NUM}`}>{formatDecimal(l.qty) ?? ''}</td>
              <td className={TD}>{l.unit_name}</td>
              <td className={`${TD} whitespace-nowrap`}>{supplierLabel(l.effective_supplied_by)}</td>
            </tr>
          ))}
          {data.lines.length === 0 && <tr><td className={TD} colSpan={8}>Bản này chưa có dòng nào.</td></tr>}
        </tbody>
      </table>
    )
  }
  //  Không dòng nào ghi chú thì bỏ hẳn cột, nhường chỗ để đơn vị và bên lo nằm gọn một dòng.
  const showNote = data.lines.some((l) => l.note.trim() !== '')
  const heads = ['STT', 'Vai', 'Mã thành phần', 'Thành phần', 'Lượng cần', 'Đơn vị', ...(showLoss ? ['Hao hụt %'] : []), 'Bên lo', ...(showNote ? ['Ghi chú'] : [])]
  const output = { baseQty: data.bom.base_qty, baseUnitName: data.bom.base_unit_name }
  const sorted = [...data.lines].sort((a, b) => a.line_no - b.line_no)
  return (
    <table className={TABLE}>
      <thead><tr>{heads.map((h) => <th key={h} className={TH}>{h}</th>)}</tr></thead>
      <tbody>
        {sorted.map((l, i) => (
          <tr key={l.id}>
            <td className={`${TD} ${NUM}`}>{i + 1}</td>
            <td className={TD}>{l.line_role_label}</td>
            <td className={TD}><ComponentCode code={l.component_code} /></td>
            <td className={TD}>{l.component_name || l.component_text}</td>
            <td className={`${TD} ${NUM}`}>{formatDecimal(l.qty) ?? ''}</td>
            <td className={`${TD} whitespace-nowrap`}>{l.qty === null ? l.unit_name : describeQtyUnit(l.unit_name, l.qty_basis, output)}</td>
            {showLoss && <td className={`${TD} ${NUM}`}>{formatDecimal(l.loss_pct) ?? ''}</td>}
            <td className={`${TD} whitespace-nowrap`}>{l.supplied_by_label}</td>
            {showNote && <td className={TD}>{l.note}</td>}
          </tr>
        ))}
        {sorted.length === 0 && <tr><td className={TD} colSpan={heads.length}>Bản này chưa có dòng nào.</td></tr>}
      </tbody>
    </table>
  )
}
