import { CalendarRange, Clock, GitBranch, Gauge, MapPin, Package, Scale, Target } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { formatDateTime } from '@/shared/utils/format-date'
import type { BomDetail } from '../types/bom'
import { formatBomValidRange, isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'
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
 * Mục chưa khai (đóng gói trống, tỷ trọng trống, chưa có hiệu lực) KHÔNG hiện; *Làm tại* và *Dùng cho* luôn hiện vì bản nào cũng có.
 * Thùng và Hộp gộp thành một ô *Quy cách đóng gói*. Dòng *Cập nhật bởi* nằm riêng bên dưới, đủ đọc.
 */
export function BomFactGrid({ bom }: { bom: BomDetail }) {
  const range = formatBomValidRange(bom.valid_from, bom.valid_to)
  const hasBase = !isBlankDecimal(bom.base_qty)
  const packing = packingText(bom)
  const isInternal = bom.purpose === PURPOSE_INTERNAL
  return (
    <div className="space-y-2">
      <dl className="grid grid-cols-2 gap-x-4 gap-y-3 max-md:gap-x-3 max-md:gap-y-2.5 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6">
        <BomFactItem
          label="Làm tại"
          icon={MapPin}
          hint={bom.processor_name ? 'Bản này giao cho nơi gia công có tên ở bên dưới làm.' : 'Dùng chung nghĩa là làm trong nhà, không giao cho nơi gia công nào.'}
        >
          {bom.processor_name || 'Dùng chung'}
        </BomFactItem>
        <BomFactItem
          label="Dùng cho"
          icon={Target}
          hint={isInternal ? 'Nội bộ: bản dùng để tính giá vốn trong nội bộ công ty.' : `${bom.purpose_label}: bản dùng để khai báo${bom.company_name ? ` của ${bom.company_name}` : ''}, không phải bản nội bộ.`}
        >
          {bom.purpose_label}
          {bom.company_name ? ` (${bom.company_name})` : null}
        </BomFactItem>
        {range && <BomFactItem label="Hiệu lực" icon={CalendarRange}>{range}</BomFactItem>}
        {hasBase && (
          <BomFactItem
            label="Công thức cho"
            icon={Scale}
            hint={`Mọi lượng ở bảng thành phần bên dưới là để làm ra ${Number(bom.base_qty)}${bom.base_unit_name ? ` ${bom.base_unit_name}` : ''}.`}
          >
            <BomDecimalCell value={bom.base_qty} suffix={bom.base_unit_name} />
          </BomFactItem>
        )}
        {packing && (
          <BomFactItem label="Quy cách đóng gói" icon={Package} hint="Số lượng đóng trong mỗi thùng và mỗi hộp, tính theo đơn vị của công thức." wide>
            {packing}
          </BomFactItem>
        )}
        {!isBlankDecimal(bom.density) && (
          <BomFactItem label="Tỷ trọng" icon={Gauge}>
            <BomDecimalCell value={bom.density} />
          </BomFactItem>
        )}
        {bom.replaces_bom_id && (
          <BomFactItem label="Thay cho" icon={GitBranch}>
            <Link to={appRoutes.production.bomDetail(bom.replaces_bom_id)} className="text-primary hover:underline">
              bản trước
            </Link>
          </BomFactItem>
        )}
      </dl>
      {bom.updated_by_name && (
        <p className="flex items-center gap-1.5 text-xs text-foreground/80">
          <Clock className="size-3.5 shrink-0 text-foreground/60" aria-hidden />
          <span>
            Cập nhật bởi <span className="font-medium text-foreground">{bom.updated_by_name}</span> · {formatDateTime(bom.updated_at)}
          </span>
        </p>
      )}
    </div>
  )
}
