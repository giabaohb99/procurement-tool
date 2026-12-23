import { formatDecimal } from '../utils/decimal-format'
import type { BomSummary, Decimal } from '../types/bom'
import { formatBomValidRange } from '../utils/bom-display'

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  if (children === null || children === undefined || children === '' || children === false) return null
  return (
    <div className="flex gap-1.5">
      <dt className="shrink-0 font-semibold">{label}:</dt>
      <dd className="min-w-0 break-words">{children}</dd>
    </div>
  )
}

/** Đầu phiếu in định mức: mã và số bản, trạng thái, sản phẩm, tên pháp lý (nếu xem được), nơi làm, quy cách thùng hộp, hiệu lực. Ô trống bỏ hẳn. */
export function BomPrintHead({ bom, legalName, mode, qty }: {
  bom: BomSummary
  legalName: string | undefined
  mode: 'levels_1' | 'all'
  qty: Decimal
}) {
  //  Quy cách 0 nghĩa là chưa khai: không in `0 / hộp`.
  const carton = Number(bom.carton_qty) > 0 ? formatDecimal(bom.carton_qty) : null
  const box = Number(bom.box_qty) > 0 ? formatDecimal(bom.box_qty) : null
  const unit = bom.base_unit_name ? ` ${bom.base_unit_name}` : ''
  const packing = [carton ? `${carton}${unit} / thùng` : '', box ? `${box}${unit} / hộp` : ''].filter(Boolean).join(' · ')
  const qtyText = formatDecimal(qty)
  return (
    <dl className="mb-3 grid grid-cols-2 gap-x-6 gap-y-0.5 text-[10pt] [@media_screen_and_(max-width:767px)]:grid-cols-1">
      <Row label="Mã định mức">{bom.code}</Row>
      <Row label="Bản">{`${bom.version_no} (${bom.status_label})${bom.is_default ? ', mặc định' : ''}`}</Row>
      <Row label="Sản phẩm">{`${bom.product_code} · ${bom.product_name}`}</Row>
      <Row label="Tên pháp lý">{legalName}</Row>
      <Row label="Làm tại">{bom.processor_name || (bom.processor_id ? `Nơi gia công số ${bom.processor_id}` : 'Làm trong nhà')}</Row>
      <Row label="Dùng cho">{bom.purpose_label}</Row>
      <Row label="Quy cách đóng gói">{packing}</Row>
      <Row label="Hiệu lực">{formatBomValidRange(bom.valid_from, bom.valid_to)}</Row>
      {mode === 'all' && qtyText && <Row label="Tính cho">{`${qtyText}${bom.base_unit_name ? ` ${bom.base_unit_name}` : ''}, mọi tầng`}</Row>}
      <Row label="Ghi chú">{bom.note}</Row>
    </dl>
  )
}
