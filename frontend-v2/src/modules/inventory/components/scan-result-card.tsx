import { ChevronRight, ScanLine } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { ProductThumbnail } from '@/modules/production/components/product-thumbnail'
import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCT_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { serialStatusTone } from '../config/serial-status'
import { subKindStyle } from '../config/sub-warehouse-kind-style'
import type { StockScanResult } from '../hooks/use-stock-scan'
import { groupStockBySite } from '../utils/scan-stock-breakdown'
import { serialItemPath } from '../utils/serial-match'
import { qtyText } from '../utils/stock-matrix'
import { ScanProductFacts } from './scan-product-facts'
import { ScanRecentMoves } from './scan-recent-moves'
import { ScanStockLots } from './scan-stock-lots'
import { ScanStockTotal } from './scan-stock-total'
import { StockScopeNotice } from './stock-scope-notice'
import { SubKindBadge } from './sub-kind-badge'

interface ScanResultCardProps {
  result: Extract<StockScanResult, { kind: 'found' }>
  onScanNext: () => void
}

/** Kết quả một lần quét (duoc-CR-906): đây là mã gì, còn bao nhiêu, đang nằm ở đâu. Bấm đầu thẻ mở trang sản phẩm. */
export function ScanResultCard({ result, onScanNext }: ScanResultCardProps) {
  const { can } = usePermission()
  const { product, stock, serial } = result
  const sites = groupStockBySite(stock.subs)
  const heading = (
    <>
      <ProductThumbnail product={product} className="size-14 shrink-0 rounded-lg" />
      <div className="min-w-0 flex-1">
        <h2 className="font-semibold wrap-anywhere">{product.code}</h2>
        <p className="line-clamp-2 text-sm text-muted-foreground">{product.name}</p>
        {product.biz_status !== PRODUCT_BIZ_STATUS_CODE.IN_USE && <Badge variant="outline" className={cn('mt-1', TONE_CLASS.pending)}>{product.biz_status_label}</Badge>}
      </div>
    </>
  )

  return (
    <div className="space-y-4 max-md:pb-20">
      <StockScopeNotice message={stock.scope_message} />
      <Card className="gap-0 overflow-hidden p-0">
        {can('product', 'read') ? (
          <Link to={appRoutes.production.productDetail(product.id)} aria-label={`Mở trang sản phẩm ${product.code}`} className="flex items-center gap-3 border-b p-4 hover:bg-muted/50 active:bg-muted">
            {heading}<ChevronRight aria-hidden className="size-5 shrink-0 text-muted-foreground" />
          </Link>
        ) : <div className="flex items-center gap-3 border-b p-4">{heading}</div>}
        {serial && (
          <div className="flex flex-wrap items-center gap-x-2 gap-y-1 border-b px-4 py-3 text-sm">
            <span className="text-muted-foreground">Số seri</span>
            <span className="font-medium wrap-anywhere">{serial.serial_no}</span>
            <Badge variant="outline" className={serialStatusTone(serial.status)}>{serial.status_label}</Badge>
            {serial.site_name && <span>{serial.site_name}</span>}
          </div>
        )}
        <ScanProductFacts product={product} stock={stock} />
        <ScanStockTotal stock={stock} />
      </Card>

      <section aria-labelledby="scan-places">
        <h3 id="scan-places" className="mb-2 text-sm font-semibold">Đang nằm ở</h3>
        <Card className="gap-0 p-0">
          {sites.length === 0 ? <p className="p-4 text-sm text-muted-foreground">Không còn ở kho nào.</p> : (
            <ul className="divide-y">
              {sites.map((site) => (
                <li key={site.key} className="px-4 py-3">
                  <div className="flex items-start gap-3">
                    <p className="min-w-0 flex-1 font-semibold">{site.name}</p>
                    <span className="font-semibold tabular-nums">{qtyText(site.qty)}</span>
                  </div>
                  <ul className="mt-2 space-y-2.5">
                    {site.rows.map((row, index) => (
                      <li key={`${row.sub_id}-${row.brand_id}-${row.company_id}-${index}`} className="flex items-start gap-3 border-l-2 pl-3 text-sm">
                        <div className="min-w-0 flex-1">
                          <p className="flex flex-wrap items-center gap-1.5">{row.sub_kind ? <SubKindBadge kind={row.sub_kind} /> : null}{![site.name, subKindStyle(row.sub_kind)?.label].includes(row.sub_name ?? '') && row.sub_name}</p>
                          <p className="mt-0.5 text-xs text-muted-foreground">{[row.brand_name, row.company_name].filter(Boolean).join(' · ')}</p>
                          {row.last_in_date && <p className="text-xs text-muted-foreground">Nhập gần nhất {formatDate(row.last_in_date)}{row.last_in_doc_code && <> · {row.last_in_doc_id ? <Link to={appRoutes.inventory.stockDocDetail(row.last_in_doc_id)} className="font-medium text-primary hover:underline">{row.last_in_doc_code}</Link> : row.last_in_doc_code}</>}</p>}
                        </div>
                        {site.rows.length > 1 && <span className="tabular-nums">{qtyText(row.qty)}</span>}
                      </li>
                    ))}
                  </ul>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </section>

      <ScanStockLots productId={product.id} />

      <ScanRecentMoves moves={stock.moves} unit={stock.product.unit_name} />

      <div className="flex gap-2 max-md:fixed max-md:inset-x-0 max-md:bottom-0 max-md:z-10 max-md:border-t max-md:bg-background max-md:p-3 md:justify-end">
        <Button asChild variant="outline" size="lg" className="max-md:flex-1">
          <Link to={serial ? serialItemPath(product.code, serial.serial_no) : appRoutes.inventory.stockItem(product.code)}>Xem toàn bộ</Link>
        </Button>
        <Button type="button" size="lg" className="max-md:flex-1 md:hidden" onClick={onScanNext}><ScanLine />Quét tiếp</Button>
      </div>
    </div>
  )
}
