import { labelOf, SUB_WAREHOUSE_KIND } from '@/shared/constants/statuses'

/**
 * Màu và nhãn của các loại kho con, kho hệ thống và Kho tổng — MỘT chỗ cho cả phân hệ Kho (bao-CR-810, mô hình kho ba cấp).
 *
 * Màu theo bản phác 8 (`doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/mockup-chi-tiet-kho.html`, lớp `b-ok`, `b-wait`,
 * `b-bad`, `b-hold`, `b-off`, `b-tr`, `b-all`): Dùng được xanh lá, Chờ kiểm vàng, Lỗi đỏ, Giữ hộ xanh dương nhạt, Hủy xám,
 * kho hệ thống (Đang vận chuyển, Kho cảng) tím, Kho tổng chàm. Màn nào cần nhãn kho con thì gọi `SubKindBadge` hoặc đọc
 * map này, không tự gõ màu.
 *
 * Số của loại kho con theo hợp đồng API (mục 3.1 `phase-01-chia-viec-va-api.md`): `SubWarehouseKind` USABLE = 1,
 * PENDING_QC = 2, DEFECT = 3, HELD = 4, SCRAP = 5 (cột `tab_warehouse.sub_kind`). Nhãn ngắn đọc từ bộ mã sinh sẵn
 * `SUB_WAREHOUSE_KIND` (bao-CR-810 rút gọn kho con: loại 5 hiện là *Chờ hủy*), không gõ tay.
 */

export const SUB_KIND = {
  USABLE: 1,
  PENDING_QC: 2,
  DEFECT: 3,
  HELD: 4,
  SCRAP: 5,
} as const

export type SubKind = (typeof SUB_KIND)[keyof typeof SUB_KIND]

/** Nhãn một loại kho con theo bộ mã sinh sẵn. */
function kindLabel(kind: SubKind): string {
  return labelOf(SUB_WAREHOUSE_KIND, String(kind))
}

/** Khóa màu: năm loại kho con (số) + kho hệ thống + Kho tổng. */
export type SubKindStyleKey = SubKind | 'system' | 'total'

export interface SubKindStyle {
  /** Nhãn ngắn ở cột *Loại*, ô lọc. */
  label: string
  /** Nhãn dài kèm ý *có tính hay không* (bảng kho con của màn chi tiết mã, màn Tồn kho). */
  longLabel: string
  /** Lớp Tailwind cho nhãn tròn (nền, viền, chữ). */
  badgeClass: string
  /** Hàng ở loại này có cộng vào Kho tổng (plan mục 2.3). */
  countsInTotal: boolean
  /** Dùng được cho sản xuất, bán. */
  usable: boolean
  /** Có giá trị tiền (Giữ hộ chỉ theo dõi số lượng). */
  hasValue: boolean
}

export const SUB_KIND_STYLE: Record<SubKindStyleKey, SubKindStyle> = {
  [SUB_KIND.USABLE]: {
    label: kindLabel(SUB_KIND.USABLE),
    longLabel: kindLabel(SUB_KIND.USABLE),
    badgeClass: 'border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-200',
    countsInTotal: true,
    usable: true,
    hasValue: true,
  },
  [SUB_KIND.PENDING_QC]: {
    label: kindLabel(SUB_KIND.PENDING_QC),
    longLabel: kindLabel(SUB_KIND.PENDING_QC),
    badgeClass: 'border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200',
    countsInTotal: true,
    usable: false,
    hasValue: true,
  },
  [SUB_KIND.DEFECT]: {
    label: kindLabel(SUB_KIND.DEFECT),
    longLabel: kindLabel(SUB_KIND.DEFECT),
    badgeClass: 'border-red-200 bg-red-50 text-red-800 dark:border-red-800 dark:bg-red-950 dark:text-red-200',
    countsInTotal: true,
    usable: false,
    hasValue: true,
  },
  [SUB_KIND.HELD]: {
    label: kindLabel(SUB_KIND.HELD),
    longLabel: `${kindLabel(SUB_KIND.HELD)}, không tính`,
    badgeClass: 'border-sky-200 bg-sky-50 text-sky-800 dark:border-sky-800 dark:bg-sky-950 dark:text-sky-200',
    countsInTotal: false,
    usable: false,
    hasValue: false,
  },
  [SUB_KIND.SCRAP]: {
    label: kindLabel(SUB_KIND.SCRAP),
    longLabel: `${kindLabel(SUB_KIND.SCRAP)}, không tính`,
    badgeClass: 'border-gray-300 bg-gray-100 text-gray-500 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-400',
    countsInTotal: false,
    usable: false,
    hasValue: true,
  },
  system: {
    label: 'Kho hệ thống',
    longLabel: 'Kho hệ thống, có tính',
    badgeClass: 'border-violet-200 bg-violet-50 text-violet-800 dark:border-violet-800 dark:bg-violet-950 dark:text-violet-200',
    countsInTotal: true,
    usable: false,
    hasValue: true,
  },
  total: {
    label: 'Kho tổng',
    longLabel: 'Kho tổng (chỉ xem)',
    badgeClass: 'border-indigo-200 bg-indigo-50 text-indigo-800 dark:border-indigo-800 dark:bg-indigo-950 dark:text-indigo-200',
    countsInTotal: true,
    usable: false,
    hasValue: true,
  },
}

/** Năm loại kho con theo thứ tự cột của bản phác — dùng cho ô lọc *Loại kho con*. */
export const SUB_KIND_ORDER: SubKind[] = [
  SUB_KIND.USABLE,
  SUB_KIND.PENDING_QC,
  SUB_KIND.DEFECT,
  SUB_KIND.HELD,
  SUB_KIND.SCRAP,
]

/**
 * Ba ngăn riêng người dùng bật / tắt ở Danh mục kho và thấy thành thẻ, cột riêng ở màn kho vật lý (bao-CR-810 rút gọn kho con,
 * plan 261216 mục 2.1): Lỗi, Chờ hủy, Giữ hộ. Ngăn Dùng được máy luôn giữ một, không hiện; Chờ kiểm không tạo nữa.
 */
export const SITE_BUCKET_KINDS: readonly SubKind[] = [SUB_KIND.DEFECT, SUB_KIND.SCRAP, SUB_KIND.HELD]

/** Kiểu của một số máy chủ trả: số lạ (bộ mã thêm loại mới mà giao diện chưa biết) thì về `null`, nơi gọi bày chữ trơn. */
export function subKindStyle(kind: number | string | null | undefined): SubKindStyle | null {
  if (kind === 'system' || kind === 'total') return SUB_KIND_STYLE[kind]
  const n = Number(kind)
  return (SUB_KIND_ORDER as number[]).includes(n) ? SUB_KIND_STYLE[n as SubKind] : null
}

/** Lớp chữ cho ô số của cột Hủy / Giữ hộ (không tính): xám, nền kẻ sọc nhạt như cột `off` của bản phác. */
export const NOT_COUNTED_CELL_CLASS = 'text-gray-400 dark:text-gray-500'
