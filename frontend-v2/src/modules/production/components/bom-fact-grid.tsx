import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { BomDetail } from '../types/bom'
import { formatBomValidRange, isBlankDecimal } from '../utils/bom-display'
import { BomDecimalCell } from './bom-decimal-cell'

const NO_PROCESSOR = 'Dùng chung'

function Fact({ label, children, wide }: { label: string; children: React.ReactNode; wide?: boolean }) {
  return (
    <div className={cn('min-w-0', wide && 'col-span-2')}>
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="break-words text-sm font-medium">{children}</dd>
    </div>
  )
}

/**
 * Lưới chỉ số của một bản: nhãn nhỏ trên, giá trị dưới. Mục chưa khai (Thùng 0, Hộp 0, Tỷ trọng trống, chưa có hiệu lực)
 * KHÔNG hiện, để lưới chỉ còn thứ có nghĩa; *Nơi làm* và *Mục đích* luôn hiện vì bản nào cũng có.
 */
export function BomFactGrid({ bom }: { bom: BomDetail }) {
  const range = formatBomValidRange(bom.valid_from, bom.valid_to)
  const hasBase = !isBlankDecimal(bom.base_qty)
  return (
    <dl className="grid grid-cols-2 gap-x-4 gap-y-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6">
      <Fact label="Nơi làm">
        {bom.processor_name || <span className="font-normal text-muted-foreground">{NO_PROCESSOR}</span>}
      </Fact>
      <Fact label="Mục đích">
        {bom.purpose_label}
        {bom.company_name ? <span className="font-normal text-muted-foreground"> ({bom.company_name})</span> : null}
      </Fact>
      {range && <Fact label="Hiệu lực">{range}</Fact>}
      {hasBase && (
        <Fact label="Đơn vị gốc">
          <BomDecimalCell value={bom.base_qty} suffix={bom.base_unit_name} />
        </Fact>
      )}
      {!isBlankDecimal(bom.carton_qty) && (
        <Fact label="Thùng">
          <BomDecimalCell value={bom.carton_qty} />
        </Fact>
      )}
      {!isBlankDecimal(bom.box_qty) && (
        <Fact label="Hộp">
          <BomDecimalCell value={bom.box_qty} />
        </Fact>
      )}
      {!isBlankDecimal(bom.density) && (
        <Fact label="Tỷ trọng">
          <BomDecimalCell value={bom.density} />
        </Fact>
      )}
      {bom.replaces_bom_id && (
        <Fact label="Thay cho">
          <Link to={appRoutes.production.bomDetail(bom.replaces_bom_id)} className="text-primary hover:underline">
            bản trước
          </Link>
        </Fact>
      )}
      {bom.updated_by_name && (
        <Fact label="Sửa lần cuối" wide>
          {bom.updated_by_name}, {formatDateTime(bom.updated_at)}
        </Fact>
      )}
    </dl>
  )
}
