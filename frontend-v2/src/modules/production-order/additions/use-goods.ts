import { useQuery } from '@tanstack/react-query'

import { usePermission } from '@/core/authorization/use-permission'
import { stockApi } from '@/modules/inventory/api/stock-api'
import { useWarehouseTree } from '@/modules/inventory/hooks/use-warehouse-sites'
import { useOrderReceipts } from '../hooks/use-production-receipts'
import type { ProductionOrderDetail } from '../types/production-order'
import type { GoodsInput, Place } from './receipt-stock'
import { useAdditions } from './store'

/**
 * Chấm màu của từng chặng. Nền, đầu bảng, nút vẫn theo màu chung của ERP; chỉ chấm nhỏ này đổi màu để nhận ra hàng đang ở đâu
 * (chủ dự án 31/12: tô nhiều màu thì không đồng bộ với phần trên của trang).
 */
export const STAGE_DOT = { make: 'bg-sky-500', processor: 'bg-amber-500', company: 'bg-indigo-400', brand: 'bg-emerald-500', back: 'bg-red-400' } as const

export interface Site { name: string; subId: number }
const COMPANY_SITE = 1
const USABLE = 1
const DRAFT = 1
const POSTED = 2

/** Mọi thứ khối Nhập kho cần: phiếu của đơn, chuyến giao thương hiệu, phiếu chuyển giữa hai kho công ty và danh sách kho đến. */
export function useGoods(order: ProductionOrderDetail) {
  const { can } = usePermission()
  const receipts = useOrderReceipts(order.id)
  const { brandTrips, siteMoves } = useAdditions()
  const mine = siteMoves.filter((move) => move.orderId === order.id)
  const tree = useWarehouseTree({ enabled: can('stock', 'read') })
  //  Phiếu kho của đơn bên phân hệ Kho: lấy mã phiếu để mở sang, và biết phiếu chuyển đã được xác nhận chưa.
  const docs = useQuery({ queryKey: ['production-additions', 'order-docs', order.code], queryFn: () => stockApi.listDocs({ q: order.code, page: 1, page_size: 100 }), enabled: can('stock_doc', 'read'), staleTime: 15_000 })
  const docOf = (code: string) => docs.data?.items.find((doc) => doc.code === code)
  const items = receipts.data?.items ?? []
  const goods: GoodsInput = { items, trips: brandTrips.filter((trip) => trip.orderId === order.id), moves: mine.filter((move) => docOf(move.code)?.status === POSTED) }
  const sites: Site[] = (tree.data?.sites ?? []).filter((site) => site.is_active && site.warehouse_type === COMPANY_SITE && site.company_id === order.company_id)
    .flatMap((site) => { const sub = site.subs.find((item) => item.sub_kind === USABLE && item.is_active); return sub ? [{ name: site.name, subId: sub.id }] : [] })
  return { loading: receipts.isLoading, activeCount: receipts.data?.active_count ?? 0, items, goods, siteMoves: mine, /** Phiếu chuyển chưa được thủ kho xác nhận: hàng còn ở kho cũ nhưng đã hứa đi. */ waitingMoves: mine.filter((move) => docOf(move.code)?.status === DRAFT), sites, docOf, canMoveBetweenSites: can('stock_doc', 'create'), canOpenDocs: can('stock_doc', 'read') }
}
export type Goods = ReturnType<typeof useGoods>
export const PLACE_NAME: Record<Place, string> = { processor: 'Đang ở nơi gia công', company: 'Đang ở kho công ty', brand: 'Đã tới thương hiệu' }
