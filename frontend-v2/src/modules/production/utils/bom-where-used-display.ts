import { BOM_QTY_BASIS, BOM_SUPPLIER } from '@/shared/constants/statuses'
import type { BomWhereUsedItem } from '../types/bom-where-used'

type Options = readonly { value: string; label: string }[]
const labelOf = (options: Options, value: number): string => options.find((o) => o.value === String(value))?.label ?? ''

/** Chữ nơi sản xuất của một dòng: trống nghĩa là bản làm trong nhà (nơi làm dùng chung). */
export const whereUsedPlace = (row: Pick<BomWhereUsedItem, 'processor_id' | 'processor_name'>): string =>
  row.processor_name || (row.processor_id ? `Nơi gia công số ${row.processor_id}` : 'Làm trong nhà')

/** Chữ cách tính lượng: *Theo đơn vị đầu ra*, *Theo một thùng*... từ bộ mã sinh sẵn. */
export const whereUsedBasis = (row: Pick<BomWhereUsedItem, 'qty_basis'>): string => labelOf(BOM_QTY_BASIS, row.qty_basis)

/** Chữ bên cấp vật tư: *Bên mình*, *Khách*, *Nơi gia công*; mã 0 (chưa ghi) thì trống. */
export const whereUsedSupplier = (row: Pick<BomWhereUsedItem, 'supplied_by'>): string => (row.supplied_by ? labelOf(BOM_SUPPLIER, row.supplied_by) : '')
