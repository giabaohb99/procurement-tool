import { SUB_WAREHOUSE_KIND_CODE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import { SERIAL_STATUS } from '../config/serial-status'
import type { StockSerialHistoryEntry, StockSerialRow } from '../types/stock-serial'

/** Chỗ đứng theo sổ seri: đang trong kho thì *Kho vật lý · ngăn*, ngăn Dùng được chỉ ghi tên kho; còn lại để trống (nhãn trạng thái nói đủ). */
export function serialPlace(row: Pick<StockSerialRow, 'status' | 'site_name' | 'warehouse_name' | 'warehouse_kind'>): string {
  if (row.status !== SERIAL_STATUS.IN_STOCK) return ''
  if (row.site_name && row.warehouse_kind === SUB_WAREHOUSE_KIND_CODE.USABLE) return row.site_name
  return [row.site_name, row.warehouse_name].filter((part, i, all) => part && all.indexOf(part) === i).join(' · ')
}

/**
 * Lần đi gần nhất. Đã ra khỏi kho: *PX00031 ngày 18/12/2026, cho Đại lý X*; đang trong kho thì phiếu gần nhất là phiếu đưa hàng
 * vào: *PN00042 ngày 22/12/2026, từ Nhà cung cấp Y*.
 */
export function serialLastMove(
  row: Pick<StockSerialRow, 'status' | 'last_doc_code' | 'last_doc_date' | 'last_partner_name'>,
): string {
  if (!row.last_doc_code) return ''
  const date = row.last_doc_date ? ` ngày ${formatDate(row.last_doc_date)}` : ''
  const word = row.status === SERIAL_STATUS.LEFT ? 'cho' : 'từ'
  const partner = row.last_partner_name ? `, ${word} ${row.last_partner_name}` : ''
  return `${row.last_doc_code}${date}${partner}`
}

/** Hướng đi của một mục lịch sử: *Kho A → Kho B*, thiếu một đầu thì chỉ ghi đầu có. */
export function serialRoute(entry: Pick<StockSerialHistoryEntry, 'from_warehouse_name' | 'to_warehouse_name'>): string {
  const { from_warehouse_name: from, to_warehouse_name: to } = entry
  if (from && to) return `${from} → ${to}`
  if (from) return `Từ ${from}`
  if (to) return `Vào ${to}`
  return ''
}

/** Ghi chú của mục lịch sử: phiếu hủy, hoặc phiếu gốc đã bị hủy. */
export function serialEntryNote(entry: Pick<StockSerialHistoryEntry, 'is_reversal' | 'cancelled'>): string {
  if (entry.is_reversal) return 'Phiếu hủy'
  if (entry.cancelled) return 'Đã hủy'
  return ''
}
