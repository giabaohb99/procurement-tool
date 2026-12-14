import { useNavigate, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCTION_CONFIRM_STATUS_CODE as PC } from '@/shared/constants/statuses'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import { formatQuantity } from '@/shared/utils/format-money'
import { CoordinationField } from '../components/coordination-field'
import { OutsourceOrderForm } from '../components/outsource-order-form'
import { useProductionOrder, useProductionOrders } from '../hooks/use-production-orders'
import { outsourceNewFromLine, readOutsourceNewParams } from '../utils/coordination-links'

/**
 * Trang lập lệnh gia công (sổ `/ui` C-02: thêm mới là trang riêng). Hai đường vào:
 * - từ dòng đơn sản xuất (`?line=&po=`, nút *Lập lệnh GC* trên đơn): điền sẵn thành phẩm, NCC, hạn, SL = phần còn lập lệnh;
 * - lệnh *Khác* (mẫu, R&D, sản xuất bù): tự chọn thành phẩm + công ty, bắt buộc ghi lý do.
 * Ở chế độ *Theo đơn sản xuất* mà chưa có dòng, trang cho chọn đơn đã xác nhận rồi chọn dòng.
 */
export function OutsourceOrderNewPage() {
  const navigate = useNavigate()
  const [search, setSearch] = useSearchParams()
  const { lineId, orderId } = readOutsourceNewParams(search)
  const mode = lineId ? 'line' : search.get('mode') === 'order' ? 'order' : 'other'
  const { can } = usePermission()
  const canReadOrders = can('production_order', 'read')

  const { data: order, isLoading } = useProductionOrder(orderId)
  const line = order?.lines?.find((l) => l.id === lineId)
  const { data: confirmedOrders } = useProductionOrders(
    { confirm_status: PC.CONFIRMED, page: 1, page_size: 100 },
    canReadOrders && mode !== 'other',
  )

  const pickMode = (next: string) => {
    if (!next) return
    const params = new URLSearchParams()
    if (next === 'order') params.set('mode', 'order')
    setSearch(params, { replace: true })
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={order ? appRoutes.production.productionOrderDetail(order.id) : appRoutes.production.outsourceOrders}
        backLabel={order ? 'Về đơn sản xuất' : 'Danh sách lệnh gia công'}
        title="Lập lệnh gia công"
      />
      <div className="max-w-5xl space-y-5">
        <Card className="gap-3 p-5">
          <ToggleGroup
            type="single"
            variant="outline"
            value={mode === 'other' ? 'other' : 'order'}
            onValueChange={pickMode}
            aria-label="Nguồn lệnh"
          >
            <ToggleGroupItem value="order" disabled={!canReadOrders}>
              Theo đơn sản xuất
            </ToggleGroupItem>
            <ToggleGroupItem value="other">Khác (mẫu, R&D, bù)</ToggleGroupItem>
          </ToggleGroup>
          {mode !== 'other' && canReadOrders && (
            <div className="grid gap-4 md:grid-cols-2">
              <CoordinationField label="Đơn sản xuất đã xác nhận" htmlFor="oon-order">
                <SearchSelect
                  id="oon-order"
                  value={orderId ? String(orderId) : search.get('po') ?? ''}
                  options={(confirmedOrders?.items ?? []).map((o) => ({
                    value: String(o.id),
                    label: `${o.code} · ${o.customer_name}`,
                    hint: o.product_summary,
                  }))}
                  placeholder="Chọn đơn…"
                  onChange={(v) => {
                    const params = new URLSearchParams({ mode: 'order' })
                    if (v) params.set('po', v)
                    setSearch(params, { replace: true })
                  }}
                />
              </CoordinationField>
              <OrderLinePicker orderIdRaw={search.get('po')} lineId={lineId} />
            </div>
          )}
        </Card>

        {mode === 'other' && (
          <OutsourceOrderForm
            source={{ mode: 'other' }}
            onSaved={(saved) => navigate(appRoutes.production.outsourceOrderDetail(saved.id), { replace: true })}
          />
        )}
        {mode === 'line' && isLoading && <Skeleton className="h-64 w-full" />}
        {mode === 'line' && !isLoading && order && line && (
          order.confirm_status !== PC.CONFIRMED ? (
            <p className="text-sm text-destructive">Đơn {order.code} chưa được QLSX xác nhận, chưa lập lệnh gia công được.</p>
          ) : line.remaining_to_plan <= 0 ? (
            <p className="text-sm text-muted-foreground">Dòng {line.product_code} đã lập lệnh đủ số cần sản xuất.</p>
          ) : (
            <OutsourceOrderForm
              key={`${order.id}-${line.id}`}
              source={{ mode: 'line', order, line }}
              onSaved={(saved) => navigate(appRoutes.production.outsourceOrderDetail(saved.id), { replace: true })}
            />
          )
        )}
        {mode === 'line' && !isLoading && (!order || !line) && (
          <p className="text-sm text-destructive">Không tìm thấy dòng đơn sản xuất để lập lệnh.</p>
        )}
      </div>
    </PageContainer>
  )
}

/** Ô chọn dòng của đơn đang chọn — chọn xong ghi `?line=&po=` lên URL để trang dựng biểu mẫu điền sẵn. */
function OrderLinePicker({ orderIdRaw, lineId }: { orderIdRaw: string | null; lineId: number }) {
  const navigate = useNavigate()
  const id = Number(orderIdRaw) > 0 ? Number(orderIdRaw) : 0
  const { data: order } = useProductionOrder(id)
  const lines = (order?.lines ?? []).filter((l) => l.remaining_to_plan > 0 || l.id === lineId)
  return (
    <CoordinationField label="Dòng thành phẩm" htmlFor="oon-line">
      <SearchSelect
        id="oon-line"
        value={lineId ? String(lineId) : ''}
        disabled={!order}
        options={lines.map((l) => ({
          value: String(l.id),
          label: `${l.product_code} — ${l.product_name}`,
          hint: `còn ${formatQuantity(l.remaining_to_plan)} ${l.unit}`,
        }))}
        placeholder={order ? 'Chọn dòng còn phải lập lệnh…' : 'Chọn đơn trước'}
        onChange={(v) => {
          if (order && v) navigate(outsourceNewFromLine(order.id, Number(v)), { replace: true })
        }}
      />
    </CoordinationField>
  )
}
