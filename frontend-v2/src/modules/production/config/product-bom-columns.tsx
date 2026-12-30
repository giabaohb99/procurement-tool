import type { ReactNode } from 'react'

import type { DataTableColumn } from '@/shared/data-table'
import { BomLabelNote } from '../components/bom-label-note'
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
  /** Câu nhắc nhãn lệch của một bản, ghi ngay dưới mã bản. */
  labelProblem: (bom: BomSummary) => string | null,
): DataTableColumn<BomSummary>[] {
  return [
    ...buildBomListColumns(pick).map((c) => {
      if (HIDDEN_KEYS.includes(c.key)) return { ...c, defaultHidden: true }
      if (c.key !== 'code') return c
      return {
        ...c,
        cell: (bom: BomSummary) => {
          const problem = labelProblem(bom)
          return <>{c.cell(bom)}{problem && <BomLabelNote text={problem} />}</>
        },
      }
    }),
    { key: 'actions', header: 'Thao tác', width: 90, align: 'center', hideable: false, stickyRight: true, cell: actionsCell },
  ]
}
