import { ITEM_ROLE_CODE, PRODUCT_DESIGN_STATUS, PRODUCT_DESIGN_STATUS_CODE as CODE } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'
import type { Product } from '../types/product'

export function getProductDesignLabel(status: number): string {
  return PRODUCT_DESIGN_STATUS.find((o) => o.value === String(status))?.label ?? '—'
}

const DESIGN_TONE: Record<number, StatusTone> = {
  [CODE.DESIGNING]: 'progress',
  [CODE.WAIT_PROCESSOR_APPROVAL]: 'pending',
  [CODE.APPROVED]: 'done',
  [CODE.PRINTED]: 'closed',
  [CODE.REPRINT_NEEDED]: 'returned',
}

export function getProductDesignTone(status: number): StatusTone {
  return DESIGN_TONE[status] ?? 'neutral'
}

/** Câu giải nghĩa từng trạng thái ở hộp đổi. Trạng thái thiết kế chỉ để theo dõi, hiện không chặn đơn nào nên câu không được hứa chặn. */
export const PRODUCT_DESIGN_STATUS_MEANING: Record<number, string> = {
  [CODE.NOT_APPLICABLE]: 'Mã này không cần thiết kế, in ấn.',
  [CODE.DESIGNING]: 'Đang làm mẫu thiết kế, chưa gửi duyệt.',
  [CODE.WAIT_PROCESSOR_APPROVAL]: 'Đã gửi mẫu, chờ nơi gia công trả lời.',
  [CODE.APPROVED]: 'Mẫu đã chốt, có thể đem in.',
  [CODE.PRINTED]: 'Đã in theo mẫu đã duyệt.',
  [CODE.REPRINT_NEEDED]: 'Mẫu hoặc bản in có chỗ sai, phải in lại.',
  [CODE.DROPPED]: 'Không dùng mẫu thiết kế này nữa.',
}

/** Máy chủ bắt ghi chú khi chuyển sang hai trạng thái này (`WORSE_DESIGN` ở `core/product_codes.py`). */
export function needsDesignStatusNote(status: number): boolean {
  return status === CODE.REPRINT_NEEDED || status === CODE.DROPPED
}

const PRINTED_ROLES: readonly number[] = [ITEM_ROLE_CODE.UNCLASSIFIED, ITEM_ROLE_CODE.PACKAGING, ITEM_ROLE_CODE.FINISHED]

/** Loại mã có thể có thiết kế, in ấn. Nguyên liệu, bán thành phẩm, phí dịch vụ thì không mời đặt trạng thái. */
export function canHaveDesign(product: Pick<Product, 'item_role'>): boolean {
  return PRINTED_ROLES.includes(product.item_role ?? ITEM_ROLE_CODE.UNCLASSIFIED)
}
