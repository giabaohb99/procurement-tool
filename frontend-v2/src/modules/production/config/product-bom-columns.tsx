import type { ReactNode } from 'react'

import type { DataTableColumn } from '@/shared/data-table'
import type { BomSummary } from '../types/bom'
import { buildBomListColumns } from './bom-list-columns'

/** Mọi dòng đều là một mã, đã ghi ở đầu trang: ẩn sẵn, ai cần thì bật ở menu Cột. */
const HIDDEN_KEYS = ['product_code', 'product_name']

/**
 * Cột bảng các bản định mức trong trang mã (duoc-CR-897): lấy NGUYÊN cột của màn *Định mức* (anh Được: hiển thị đầy đủ như trang định
 * mức) để hai nơi luôn giống nhau, thêm cột menu thao tác ghim ở mép phải.
 */
export function buildProductBomColumns(
  pick: { isPicked: (id: number) => boolean; toggle: (bom: BomSummary) => void },
  actionsCell: (bom: BomSummary) => ReactNode,
): DataTableColumn<BomSummary>[] {
  return [
    ...buildBomListColumns(pick).map((c) => (HIDDEN_KEYS.includes(c.key) ? { ...c, defaultHidden: true } : c)),
    { key: 'actions', header: 'Thao tác', width: 90, align: 'center', hideable: false, stickyRight: true, cell: actionsCell },
  ]
}
