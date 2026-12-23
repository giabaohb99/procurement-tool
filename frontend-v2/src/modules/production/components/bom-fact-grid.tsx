import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { formatDateTime } from '@/shared/utils/format-date'
import type { BomDetail } from '../types/bom'
import { formatBomValidRange, isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
import { BomFactHelp, type BomFactHint } from './bom-fact-help'
import { BomFactItem } from './bom-fact-item'

/** Mã `purpose` của bản nội bộ (`BOM_PURPOSE`); mục đích khác (thuế) thì giải thích là bản khai thuế. */
const PURPOSE_INTERNAL = 1

/** Quy cách đóng gói gộp một ô: "12 Chai / thùng · 6 Chai / hộp"; chỉ ghi mục nào có số. */
function packingText(bom: BomDetail): string {
  const unit = bom.base_unit_name ? ` ${bom.base_unit_name}` : ''
  const parts: string[] = []
  if (!isBlankDecimal(bom.carton_qty)) parts.push(`${Number(bom.carton_qty)}${unit} / thùng`)
  if (!isBlankDecimal(bom.box_qty)) parts.push(`${Number(bom.box_qty)}${unit} / hộp`)
  return parts.join(' · ')
}

/**
 * Lưới thông tin của một bản (duoc-CR-836: nhãn đổi sang chữ dễ hiểu, mỗi mục có biểu tượng và lời giải thích ở nút (i)).
 * Mục chưa khai (tỷ trọng trống, chưa có hiệu lực) KHÔNG hiện; *Làm tại* và *Dùng cho* luôn hiện vì bản nào cũng có.
 * Thùng và Hộp gộp thành một ô *Quy cách đóng gói*, luôn hiện: chưa khai thì ghi *Chưa khai* để người xem biết ô này có tồn tại (duoc-CR-875). Dòng *Cập nhật bởi* nằm riêng bên dưới, đủ đọc.
 */
export function BomFactGrid({ bom }: { bom: BomDetail }) {
  const range = formatBomValidRange(bom.valid_from, bom.valid_to)
  const hasBase = !isBlankDecimal(bom.base_qty)
  const packing = packingText(bom)
  const isInternal = bom.purpose === PURPOSE_INTERNAL
  const placeHint = bom.processor_name ? 'Bản này giao cho nơi gia công có tên ở bên dưới làm.' : 'Làm trong nhà là không giao cho nơi gia công nào.'
  const purposeHint = isInternal
    ? 'Nội bộ: bản dùng để tính giá vốn trong nội bộ công ty.'
    : `${bom.purpose_label}: bản dùng để khai báo${bom.company_name ? ` của ${bom.company_name}` : ''}, không phải bản nội bộ.`
  const baseHint = `Mọi lượng ở bảng thành phần bên dưới là để làm ra ${Number(bom.base_qty)}${bom.base_unit_name ? ` ${bom.base_unit_name}` : ''}.`
  const packHint = 'Số lượng đóng trong mỗi thùng và mỗi hộp, tính theo đơn vị của công thức. Khai ở nút Sửa, ô Quy cách thùng và Quy cách hộp.'
  const hints: BomFactHint[] = [
    { label: 'Làm tại', text: placeHint },
    { label: 'Dùng cho', text: purposeHint },
    ...(hasBase ? [{ label: 'Công thức cho', text: baseHint }] : []),
    { label: 'Quy cách đóng gói', text: packHint },
  ]
  return (
    <div className="space-y-2">
      <dl className="grid grid-cols-2 gap-x-4 gap-y-3 max-md:gap-y-1.5 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6">
        <BomFactItem
          label="Làm tại"
          hint={placeHint}
        >
          {bom.processor_name || 'Làm trong nhà'}
        </BomFactItem>
        <BomFactItem
          label="Dùng cho"
          hint={purposeHint}
        >
          {bom.purpose_label}
          {bom.company_name ? ` (${bom.company_name})` : null}
        </BomFactItem>
        {range && <BomFactItem label="Hiệu lực">{range}</BomFactItem>}
        {hasBase && (
          <BomFactItem
            label="Công thức cho"
            hint={baseHint}
          >
            <BomDecimalCell value={bom.base_qty} suffix={bom.base_unit_name} />
          </BomFactItem>
        )}
        <BomFactItem label="Quy cách đóng gói" hint={packHint} wide>
          {packing || <span className="font-normal text-muted-foreground">Chưa khai</span>}
        </BomFactItem>
        {!isBlankDecimal(bom.density) && (
          <BomFactItem label="Tỷ trọng">
            <BomDecimalCell value={bom.density} />
          </BomFactItem>
        )}
        {bom.replaces_bom_id && (
          <BomFactItem label="Thay cho">
            <Link to={appRoutes.production.bomDetail(bom.replaces_bom_id)} className="-my-1 inline-block py-1 text-primary hover:underline">
              bản trước
            </Link>
          </BomFactItem>
        )}
      </dl>
      {/* Điện thoại: người cập nhật bên trái, nút giải thích bên phải, chung MỘT hàng (duoc-CR-860). */}
      <div className="flex items-center justify-between gap-3">
        {bom.updated_by_name && (
          <p className="min-w-0 text-xs text-muted-foreground max-md:text-[11px]">
            Cập nhật bởi{' '}
            <span className="font-medium text-foreground/80">{bom.updated_by_name}</span> · {formatDateTime(bom.updated_at)}
          </p>
        )}
        <BomFactHelp hints={hints} />
      </div>
    </div>
  )
}
