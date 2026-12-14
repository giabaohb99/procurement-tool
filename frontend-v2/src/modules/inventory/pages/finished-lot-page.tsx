import { useMemo, useState } from 'react'
import { History, Package, Save, Warehouse } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { finishedStockApi } from '../api/finished-stock-api'
import { StockStatusPill } from '../components/stock-status-pill'
import { useFinishedLot, useFinishedStockAction } from '../hooks/use-finished-stock'
import type { FinishedLotDetail, FinishedLotMove, FinishedLotStock } from '../types/finished-stock'
import { describeDaysLeft, describeLot, expiryTone, stockPlanTone } from '../utils/finished-stock-rules'

/** Trang một lô thành phẩm: mở là sửa được số lô, ngày sản xuất, HSD (sổ `/ui` UX-01); số lượng chỉ đổi qua phiếu kho. */
export function FinishedLotPage() {
  const { id } = useParams()
  const { data: lot, isLoading, isError } = useFinishedLot(Number(id ?? 0))
  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (isError || !lot) return <NotFoundPage />
  return <FinishedLotView key={`${lot.id}-${lot.lot_no}-${lot.mfg_date}-${lot.expiry_date}-${lot.note}`} lot={lot} />
}

function Info({ label, children, wide }: { label: string; children: React.ReactNode; wide?: boolean }) {
  return (
    <div className={wide ? 'sm:col-span-2' : undefined}>
      <Label className="mb-1.5 block text-xs text-muted-foreground">{label}</Label>
      {children}
    </div>
  )
}

function FinishedLotView({ lot }: { lot: FinishedLotDetail }) {
  const { can } = usePermission()
  const editable = can('finished_lot', 'write')
  const { run, busy } = useFinishedStockAction()
  const [form, setForm] = useState({ lot_no: lot.lot_no, mfg_date: lot.mfg_date, expiry_date: lot.expiry_date, note: lot.note })
  const dirty =
    form.lot_no !== lot.lot_no || form.mfg_date !== lot.mfg_date || form.expiry_date !== lot.expiry_date || form.note !== lot.note
  const total = lot.stock.reduce((sum, s) => sum + s.qty, 0)

  const save = () => {
    if (form.mfg_date && form.expiry_date && form.expiry_date < form.mfg_date) {
      toast.error('Hạn sử dụng trước ngày sản xuất', { position: 'top-center' })
      return
    }
    void run(() => finishedStockApi.updateLot(lot.id, form), 'Đã lưu lô')
  }

  const stockColumns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'warehouse_code', header: 'Kho', width: 220 },
      { key: 'qty', header: 'Tồn', width: 120, align: 'right' },
      { key: 'held', header: 'Đang giữ cho đơn', width: 140, align: 'right' },
      { key: 'free', header: 'Còn dùng được', width: 140, align: 'right' },
    ],
    [],
  )
  const moveColumns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'at', header: 'Thời gian', width: 150 },
      { key: 'type_name', header: 'Loại giao dịch', width: 190, wrap: true },
      { key: 'warehouse_code', header: 'Kho', width: 140 },
      { key: 'qty', header: 'Số lượng', width: 110, align: 'right' },
      { key: 'note', header: 'Chứng từ', width: 260, wrap: true },
      { key: 'operator_name', header: 'Người ghi', width: 170 },
    ],
    [],
  )
  const renderMove = (key: string, row: FinishedLotMove) => {
    if (key === 'at') return formatDateTime(row.at)
    if (key === 'qty') {
      return (
        <span className={row.qty < 0 ? 'tabular-nums text-destructive' : 'tabular-nums text-success'}>
          {row.qty > 0 ? '+' : ''}
          {formatQuantity(row.qty)}
        </span>
      )
    }
    return (row as Record<string, unknown>)[key] as string
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.inventory.finishedLots}
        backLabel="Tồn kho thành phẩm"
        title={`${lot.product_code} · ${describeLot(lot)}`}
        badges={<StockStatusPill label={lot.expiry_state_label} tone={expiryTone(lot.expiry_state)} />}
        primaryActions={
          editable ? (
            <Button type="button" onClick={save} disabled={busy || !dirty}>
              <Save />
              Lưu
            </Button>
          ) : undefined
        }
      />
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={Package} title="Thông tin lô" extra={lot.source_label} />
            <div className="grid gap-4 sm:grid-cols-2">
              <Info label="Mã hàng">
                <ReadOnlyValue>{lot.product_code}</ReadOnlyValue>
              </Info>
              <Info label="Công ty sở hữu">
                <ReadOnlyValue>{lot.company_name}</ReadOnlyValue>
              </Info>
              <Info label="Tên hàng" wide>
                <ReadOnlyValue multiline>{lot.product_name}</ReadOnlyValue>
              </Info>
              <Info label="Số lô">
                {editable ? (
                  <Input
                    aria-label="Số lô"
                    maxLength={50}
                    placeholder={lot.receipt_code ? `Chưa có số lô (lần nhập ${lot.receipt_code})` : 'Chưa có số lô'}
                    value={form.lot_no}
                    onChange={(e) => setForm((f) => ({ ...f, lot_no: e.target.value }))}
                  />
                ) : (
                  <ReadOnlyValue>{lot.lot_no}</ReadOnlyValue>
                )}
              </Info>
              <Info label="Mã lệnh sản xuất">
                <ReadOnlyValue>
                  {lot.outsource_order_id > 0 && can('outsource_order', 'read') ? (
                    <Link
                      className="text-primary underline-offset-2 hover:underline"
                      to={appRoutes.production.outsourceOrderDetail(lot.outsource_order_id)}
                    >
                      {lot.outsource_order_code}
                    </Link>
                  ) : (
                    lot.outsource_order_code
                  )}
                </ReadOnlyValue>
              </Info>
              <Info label="Ngày sản xuất">
                {editable ? (
                  <DatePicker value={form.mfg_date ?? ''} clearable onChange={(v) => setForm((f) => ({ ...f, mfg_date: v || null }))} />
                ) : (
                  <ReadOnlyValue>{formatDate(lot.mfg_date)}</ReadOnlyValue>
                )}
              </Info>
              <Info label={lot.days_left === null ? 'Hạn sử dụng' : `Hạn sử dụng (${describeDaysLeft(lot.days_left)})`}>
                {editable ? (
                  <DatePicker value={form.expiry_date ?? ''} clearable onChange={(v) => setForm((f) => ({ ...f, expiry_date: v || null }))} />
                ) : (
                  <ReadOnlyValue>{formatDate(lot.expiry_date)}</ReadOnlyValue>
                )}
              </Info>
              <Info label="Nơi sản xuất">
                <ReadOnlyValue multiline>{lot.producer_name}</ReadOnlyValue>
              </Info>
              <Info label="Đơn sản xuất">
                <ReadOnlyValue>{lot.production_order_code}</ReadOnlyValue>
              </Info>
              <Info label="Nhập kho lúc">
                <ReadOnlyValue>{formatDateTime(lot.stocked_at)}</ReadOnlyValue>
              </Info>
              <Info label="Số lượng nhập ban đầu">
                <ReadOnlyValue>{`${formatQuantity(lot.qty_in) || '0'} ${lot.unit}`}</ReadOnlyValue>
              </Info>
              <Info label="Ghi chú" wide>
                {editable ? (
                  <Textarea
                    aria-label="Ghi chú"
                    rows={2}
                    maxLength={500}
                    value={form.note}
                    onChange={(e) => setForm((f) => ({ ...f, note: e.target.value }))}
                  />
                ) : (
                  <ReadOnlyValue multiline>{lot.note}</ReadOnlyValue>
                )}
              </Info>
            </div>
          </Card>

          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={Warehouse} title="Đang ở kho nào" extra={`Tổng ${formatQuantity(total) || '0'} ${lot.unit}`} />
            <LinesTable
              columns={stockColumns}
              rows={lot.stock}
              storageKey="inventory.finished-lot.stock"
              rowKey={(r) => r.warehouse_code}
              renderCell={(key, row: FinishedLotStock) =>
                key === 'warehouse_code' ? row.warehouse_code : formatQuantity(row[key as 'qty' | 'held' | 'free']) || '0'
              }
              title="Tồn theo kho"
              emptyMessage="Lô này đã xuất hết."
            />
            {lot.plans.length > 0 && (
              <div className="space-y-1.5">
                <p className="text-xs font-medium text-muted-foreground">Đơn hàng giữ hoặc đã lấy lô này</p>
                <ul className="space-y-1 text-sm">
                  {lot.plans.map((p) => (
                    <li key={p.id} className="flex flex-wrap items-center gap-2">
                      {can('stock_plan', 'read') ? (
                        <Link className="text-primary underline-offset-2 hover:underline" to={appRoutes.inventory.stockPlanDetail(p.id)}>
                          {p.code}
                        </Link>
                      ) : (
                        <span>{p.code}</span>
                      )}
                      <span>
                        {p.sales_order_code} · {p.customer_name}
                      </span>
                      <StockStatusPill label={p.status_label} tone={stockPlanTone(p.status)} />
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </Card>

          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={History} title="Nhập xuất của lô" />
            <LinesTable
              columns={moveColumns}
              rows={lot.moves}
              storageKey="inventory.finished-lot.moves"
              rowKey={(r) => r.id}
              renderCell={renderMove}
              title="Sổ nhập xuất"
              emptyMessage="Lô chưa có giao dịch nào."
            />
          </Card>
        </div>
        <div className="min-w-0 space-y-5">
          <DocumentComments entity="finished_lot" entityId={lot.id} />
          <AuditTimeline entity="finished_lot" entityId={lot.id} />
        </div>
      </div>
    </PageContainer>
  )
}
