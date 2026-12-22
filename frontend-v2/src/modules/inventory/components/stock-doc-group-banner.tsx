import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_DOC_STATUS_CODE, SUB_WAREHOUSE_KIND_CODE } from '@/shared/constants/statuses'
import type { StockDocGroup } from '../types/stock-doc'
import { binLabel } from '../utils/warehouse-label'
import { SubKindBadge } from './sub-kind-badge'

interface StockDocGroupBannerProps {
  group: StockDocGroup
  /** Phiếu đang xem: in đậm, không thành liên kết. */
  currentId: number
}

/**
 * Băng *Lần nhập này gồm N phiếu* (bản phác 16/12 mục 2; plan 261216 mục 2.3): phiếu nhập lập ở kho vật lý, xác nhận xong máy
 * tách theo kho con; mỗi phiếu một liên kết kèm tên kho con. Hiện ở cả phiếu gốc lẫn phiếu tách ra. Nhóm chỉ còn một phiếu
 * (mọi dòng cùng một kho con) thì không hiện.
 */
export function StockDocGroupBanner({ group, currentId }: StockDocGroupBannerProps) {
  if (group.docs.length < 2) return null
  const root = group.docs.find((item) => item.is_root)
  //  Kho cũ còn nhiều ngăn Dùng được (*Nguyên liệu*, *Bao bì*): giữ tên ngăn, kẻo hai phiếu cùng ghi *Dùng được*.
  const severalUsable = group.docs.filter((item) => item.sub_kind === SUB_WAREHOUSE_KIND_CODE.USABLE).length > 1
  const cancelled = group.docs.every((item) => item.status === STOCK_DOC_STATUS_CODE.CANCELLED)
  return (
    <div
      role="status"
      aria-label="Nhóm phiếu của lần nhập"
      className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm dark:border-emerald-800 dark:bg-emerald-950"
    >
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
        <span>Lần nhập này gồm {group.docs.length} phiếu (máy tách theo ngăn):</span>
        {group.docs.map((item) => {
          const label = item.doc_no || `#${item.id}`
          const content = (
            <>
              {label}
              <SubKindBadge kind={item.sub_kind} className="ml-1.5">
                {binLabel(item.warehouse_name, severalUsable ? undefined : item.sub_kind) || 'Ngăn'}
              </SubKindBadge>
            </>
          )
          return item.id === currentId ? (
            <span key={item.id} className="inline-flex items-center font-semibold" aria-current="page">
              {content}
            </span>
          ) : (
            <Link
              key={item.id}
              to={appRoutes.inventory.stockDocDetail(item.id)}
              className="inline-flex items-center font-semibold text-primary hover:underline"
            >
              {content}
            </Link>
          )
        })}
      </div>
      <p className="mt-1.5 text-xs text-muted-foreground">
        {cancelled
          ? 'Cả lần nhập đã hủy.'
          : `Hủy một phiếu thì cả ${group.docs.length} phiếu cùng hủy. Duyệt và in đi theo cả lần nhập${
              root && root.id !== currentId ? `, ở phiếu gốc ${root.doc_no || `#${root.id}`}` : ''
            } (một tờ in, có cột Ngăn nhận).`}
      </p>
    </div>
  )
}
