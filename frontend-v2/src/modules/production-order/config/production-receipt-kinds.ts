import type { StatusTone } from '@/shared/ui/status-tone'
import type { LabResult, ReceiptKind, ReceiptWarehouses } from '../types/production-receipt'

/** Kho xuất, kho nhận của từng loại (hop-dong-api.md mục 7.1). `null` là không có đầu đó. */
export const RECEIPT_KINDS: Record<
  ReceiptKind,
  { label: string; from: keyof ReceiptWarehouses | null; to: keyof ReceiptWarehouses }
> = {
  1: { label: 'Nhập thành phẩm', from: null, to: 'processor' },
  2: { label: 'Nhập mẫu', from: null, to: 'processor' },
  3: { label: 'Nhập dư', from: null, to: 'processor' },
  4: { label: 'Nhận về kho', from: 'processor', to: 'company' },
  5: { label: 'Trả hàng', from: 'company', to: 'processor' },
}

export const RECEIPT_KIND_LIST = [1, 2, 3, 4, 5] as const satisfies readonly ReceiptKind[]

/** Loại hàng do nơi gia công làm ra: có ngày sản xuất, tính vào số đã sản xuất. */
export function isProducedKind(kind: ReceiptKind): boolean {
  return kind <= 3
}

/** Chữ của ô Lab ở bảng chỉ xem. */
export function labText(result: LabResult, resolved: boolean, sentDate: string | null): { text: string; tone: StatusTone } | null {
  if (result === 1) return { text: 'Đạt', tone: 'done' }
  if (result === 2) return { text: resolved ? 'Không đạt, đã có phương án' : 'Không đạt', tone: resolved ? 'pending' : 'danger' }
  return sentDate ? { text: 'Chờ kết quả', tone: 'pending' } : null
}
