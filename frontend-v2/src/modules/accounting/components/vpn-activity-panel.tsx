import { History, RefreshCw } from 'lucide-react'
import { type ReactNode, useMemo, useState } from 'react'

import { DataTablePagination } from '@/shared/data-table/data-table-pagination'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { Label } from '@/shared/ui/label'
import { cn } from '@/shared/utils/cn'
import { useVpnActivity } from '../hooks/use-vpn'
import { toVpnActivityItems } from '../utils/vpn-activity'
import { VPN_FILTER_ALL, toVpnFilterOptions } from '../utils/vpn-filter-options'
import { VpnActivityTimeline } from './vpn-activity-timeline'
import { VpnFilterSelect } from './vpn-filter-select'

interface VpnActivityPanelProps {
  /** Số dòng mỗi trang lúc mở: màn Phiên kết nối 50, trang Tổng quan 15 (như webvpn). */
  defaultPageSize?: number
  className?: string
}

/**
 * Khối "Hoạt động" có thanh lọc — khuôn y khối Hoạt động ở trang chủ webvpn (anh Được 07/12/2026): lọc Nhân sự · Máy
 * chủ · Từ ngày · Đến ngày, phân trang, mỗi dòng "Tên — động từ máy chủ · thời gian truy cập", dòng dưới giờ · IP.
 * Dùng chung cho màn Phiên kết nối và trang Tổng quan. Máy chủ gộp + xếp + phân trang sẵn (`GET /api/vpn/activity`);
 * lọc máy chủ thì không còn dòng đăng nhập app (app không gắn máy chủ nào). Dòng chỉ để xem, không nút thao tác — y
 * webvpn (anh Được 07/12/2026); ngắt phiên / chặn IP làm ở khối Giám sát truy cập.
 */
export function VpnActivityPanel({ defaultPageSize = 50, className }: VpnActivityPanelProps) {
  const [personId, setPersonId] = useState(VPN_FILTER_ALL)
  const [serverId, setServerId] = useState(VPN_FILTER_ALL)
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')
  const [pageSize, setPageSize] = useState(defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([personId, serverId, dateFrom, dateTo, pageSize])
  //  Chuỗi `yyyy-mm-dd` so được bằng phép so chuỗi. Khoảng ngược thì không gọi (máy chủ sẽ trả 422).
  const rangeInvalid = Boolean(dateFrom && dateTo && dateFrom > dateTo)
  const { data, isLoading, isError, isFetching, refetch } = useVpnActivity(
    {
      page,
      page_size: pageSize,
      remote_user_id: Number(personId) || undefined,
      server_id: Number(serverId) || undefined,
      date_from: dateFrom || undefined,
      date_to: dateTo || undefined,
    },
    !rangeInvalid,
  )
  const items = useMemo(() => toVpnActivityItems(data?.items), [data?.items])
  const filtered = personId !== VPN_FILTER_ALL || serverId !== VPN_FILTER_ALL || Boolean(dateFrom || dateTo)

  const resetFilters = () => {
    setPersonId(VPN_FILTER_ALL)
    setServerId(VPN_FILTER_ALL)
    setDateFrom('')
    setDateTo('')
  }

  let body: ReactNode
  if (rangeInvalid) {
    body = <p className="py-10 text-center text-sm text-destructive">Từ ngày phải trước hoặc bằng Đến ngày.</p>
  } else if (isLoading) {
    body = <p className="py-10 text-center text-sm text-muted-foreground">Đang tải…</p>
  } else if (isError) {
    body = <p className="py-10 text-center text-sm text-destructive">Không tải được hoạt động. Bấm Làm mới để thử lại.</p>
  } else if (items.length === 0) {
    body = (
      <p className="py-10 text-center text-sm text-muted-foreground">
        {filtered ? 'Không có hoạt động nào khớp bộ lọc.' : 'Chưa có hoạt động nào được ghi nhận.'}
      </p>
    )
  } else {
    body = <VpnActivityTimeline items={items} />
  }

  return (
    <Card className={cn('gap-0 py-0', className)}>
      <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex shrink-0 items-center gap-2 text-base">
          <History className="size-4 text-muted-foreground" aria-hidden />
          Hoạt động
          {data && !rangeInvalid && <span className="text-sm font-normal text-muted-foreground">({data.total})</span>}
        </CardTitle>
        <div className="ml-auto flex items-center gap-2">
          <Button variant="outline" size="sm" onClick={() => refetch()} disabled={isFetching || rangeInvalid}>
            <RefreshCw className={cn('size-4', isFetching && 'animate-spin')} aria-hidden />
            Làm mới
          </Button>
        </div>
      </CardHeader>
      <CardContent className="px-4 pb-3">
        {/*  Điện thoại: lưới 2 × 2 (Nhân sự | Máy chủ, Từ ngày | Đến ngày), ô giãn hết nửa hàng — bản cũ bốn ô
             bề rộng cố định xếp dọc, chiếm gần nửa màn trước dòng hoạt động đầu tiên. Từ `sm` giữ hàng ngang
             như cũ (duoc-CR-806). */}
        <div className="grid grid-cols-2 items-end gap-3 border-b py-3 sm:flex sm:flex-wrap">
          <div className="grid min-w-0 gap-1.5">
            <Label className="text-xs text-muted-foreground">Nhân sự</Label>
            <VpnFilterSelect
              className="w-full sm:w-56"
              value={personId}
              onChange={setPersonId}
              allLabel="Tất cả nhân sự"
              searchPlaceholder="Tìm nhân sự…"
              options={toVpnFilterOptions(data?.filters?.people)}
            />
          </div>
          <div className="grid min-w-0 gap-1.5">
            <Label className="text-xs text-muted-foreground">Máy chủ</Label>
            <VpnFilterSelect
              className="w-full sm:w-56"
              value={serverId}
              onChange={setServerId}
              allLabel="Tất cả máy chủ"
              searchPlaceholder="Tìm máy chủ…"
              options={toVpnFilterOptions(data?.filters?.servers)}
            />
          </div>
          <div className="grid min-w-0 gap-1.5">
            <Label className="text-xs text-muted-foreground">Từ ngày</Label>
            <DatePicker className="w-full sm:w-40" value={dateFrom} onChange={setDateFrom} placeholder="dd/mm/yyyy" />
          </div>
          <div className="grid min-w-0 gap-1.5">
            <Label className="text-xs text-muted-foreground">Đến ngày</Label>
            <DatePicker className="w-full sm:w-40" value={dateTo} onChange={setDateTo} placeholder="dd/mm/yyyy" />
          </div>
          {filtered && (
            <Button variant="ghost" size="sm" className="col-span-2 mb-0.5 justify-self-start" onClick={resetFilters}>
              Xóa lọc
            </Button>
          )}
        </div>
        {body}
        {!rangeInvalid && (
          <div className="border-t pt-3 empty:hidden">
            <DataTablePagination
              page={page}
              pageSize={pageSize}
              total={data?.total ?? 0}
              onPageChange={setPage}
              onPageSizeChange={setPageSize}
              unitLabel="hoạt động"
            />
          </div>
        )}
      </CardContent>
    </Card>
  )
}
