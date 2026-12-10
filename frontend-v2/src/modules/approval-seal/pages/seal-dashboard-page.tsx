import {
  AlertCircle,
  Building2,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  List,
  Plus,
  SlidersHorizontal,
  Stamp,
} from 'lucide-react'
import { useMemo, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { BarList } from '@/shared/ui/bar-list'
import { Button } from '@/shared/ui/button'
import { ChartCard } from '@/shared/ui/chart'
import { ColumnChart } from '@/shared/ui/column-chart'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { DonutChart, type DonutSlice } from '@/shared/ui/donut-chart'
import {
  DropdownMenu,
  DropdownMenuCheckboxItem,
  DropdownMenuContent,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { StatCard } from '@/shared/ui/stat-card'
import { cn } from '@/shared/utils/cn'
import { SealDirectoryGlanceCard } from '../components/seal-directory-glance-card'
import { SealQueueList } from '../components/seal-queue-list'
import { useSealDashboard } from '../hooks/use-seal-dashboard'
import { SEAL_STATUS, SEAL_STATUS_CHART_COLOR, SEAL_STATUS_LABELS } from '../types/seal-request'

/** Các khối bảng/biểu đồ có thể ẩn/hiện trên trang tổng quan. */
type BlockKey =
  'recent' | 'approve' | 'clerk' | 'director' | 'trend' | 'status' | 'company' | 'directory'

const BLOCK_LABELS: Record<BlockKey, string> = {
  recent: 'Phiếu gần đây của tôi',
  approve: 'Chờ phê duyệt',
  clerk: 'Chờ đóng dấu',
  director: 'Yêu cầu đã phê duyệt',
  trend: 'Số phiếu theo tháng',
  status: 'Theo trạng thái',
  company: 'Theo công ty',
  directory: 'Danh mục & Văn thư',
}

// Mặc định KHÔNG ẨN khối nào để trang đầy đủ thông tin và sống động ngay khi mở
const DEFAULT_HIDDEN: BlockKey[] = []

function toYmd(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function defaultReportRange(): { from: string; to: string } {
  const to = new Date()
  const from = new Date()
  from.setDate(to.getDate() - 29)
  return { from: toYmd(from), to: toYmd(to) }
}

/**
 * Tổng quan Duyệt dấu — Layout mới phong phú, đa chiều:
 *  1. Thanh công cụ & Bộ lọc thời gian chuẩn ERP
 *  2. Dải KPI metrics toàn diện theo vai trò và tổng thể
 *  3. Hàng đợi công việc (Chờ duyệt / Chờ đóng dấu / Phiếu gần đây) hiển thị mặc định
 *  4. Sơ đồ quy trình trình ký & đóng dấu 4 bước chuẩn hóa
 *  5. Thống kê xu hướng tháng, cơ cấu trạng thái, và phân bổ theo công ty
 *  6. Danh mục con dấu lưu hành & Đội ngũ văn thư phụ trách
 */
export function SealDashboardPage() {
  const { can } = usePermission()

  const [reportRange, setReportRange] = useState(defaultReportRange)
  const hasRange = Boolean(reportRange.from || reportRange.to)
  const { data, isLoading } = useSealDashboard({
    date_from: reportRange.from || undefined,
    date_to: reportRange.to || undefined,
  })

  const mine = data?.mine
  const approve = data?.approve
  const clerk = data?.clerk
  const director = data?.director
  const stats = data?.stats

  const mineByStatus = mine?.by_status ?? {}
  const mineTotal = Object.values(mineByStatus).reduce((sum, n) => sum + n, 0)

  // Tổng số phiếu trong kỳ tính từ stats
  const totalStatsCount = useMemo(() => {
    return (stats?.by_status ?? []).reduce((acc, curr) => acc + curr.value, 0)
  }, [stats])

  const completedStatsCount = useMemo(() => {
    const item = (stats?.by_status ?? []).find((s) => s.key === SEAL_STATUS.completed)
    return item?.value ?? 0
  }, [stats])

  const available = useMemo<Record<BlockKey, boolean>>(
    () => ({
      recent: Boolean(mine),
      approve: Boolean(approve),
      clerk: Boolean(clerk),
      director: Boolean(director),
      trend: Boolean(stats),
      status: Boolean(stats),
      company: Boolean(stats),
      directory: true,
    }),
    [mine, approve, clerk, director, stats],
  )

  const [hidden, setHidden] = useState<Set<BlockKey>>(() => new Set(DEFAULT_HIDDEN))
  const shows = (k: BlockKey) => available[k] && !hidden.has(k)
  const toggle = (k: BlockKey) =>
    setHidden((prev) => {
      const next = new Set(prev)
      if (next.has(k)) next.delete(k)
      else next.add(k)
      return next
    })
  const menuKeys = (Object.keys(BLOCK_LABELS) as BlockKey[]).filter((k) => available[k])

  const requestsRoute = appRoutes.approvalSeal.requests
  const withStatus = (status: number) => `${requestsRoute}?status=${status}`

  // Gom các hàng đợi công việc
  const queueCards: ReactNode[] = []
  if (shows('approve') && approve && approve.items.length > 0) {
    queueCards.push(
      <SealQueueList
        key="approve"
        icon={ClipboardCheck}
        tone="amber"
        title="Chờ phê duyệt"
        description="Phiếu đang chờ bạn thẩm định và duyệt"
        rows={approve.items}
        total={approve.pending}
        isLoading={isLoading}
        emptyMessage="Không có phiếu chờ duyệt."
        viewAllTo={withStatus(SEAL_STATUS.pending)}
      />,
    )
  }

  if (shows('clerk') && clerk && clerk.queue.length > 0) {
    queueCards.push(
      <SealQueueList
        key="clerk"
        icon={Stamp}
        tone="blue"
        title="Chờ đóng dấu"
        description="Đã duyệt, sẵn sàng dập dấu"
        rows={clerk.queue}
        total={clerk.to_stamp}
        isLoading={isLoading}
        emptyMessage="Không có phiếu chờ đóng dấu."
        viewAllTo={withStatus(SEAL_STATUS.approved)}
      />,
    )
  }

  if (shows('director') && director && director.items.length > 0) {
    queueCards.push(
      <SealQueueList
        key="director"
        icon={CheckCircle2}
        title="Yêu cầu đã phê duyệt"
        description="Phiếu đã duyệt của công ty bạn"
        rows={director.items}
        total={director.count}
        isLoading={isLoading}
        emptyMessage="Chưa có yêu cầu nào."
        viewAllTo={withStatus(SEAL_STATUS.approved)}
      />,
    )
  }

  if (shows('recent')) {
    queueCards.push(
      <SealQueueList
        key="recent"
        icon={Clock}
        title="Phiếu gần đây của tôi"
        description="Yêu cầu đóng dấu do bạn khởi tạo"
        rows={mine?.recent ?? []}
        total={mineTotal}
        isLoading={isLoading}
        //  Danh sách này TRỘN nhiều trạng thái (nháp, chờ duyệt, xong) nên phải
        //  bày huy hiệu; ba hàng đợi trên thì mọi dòng cùng một trạng thái,
        //  bày vào chỉ là một cột chữ lặp lại.
        showStatus
        emptyMessage="Bạn chưa tạo yêu cầu đóng dấu nào."
        viewAllTo={requestsRoute}
      />,
    )
  }

  // Lát bánh biểu đồ trạng thái — màu khai theo MÃ trạng thái (xem ghi chú ở
  // `SEAL_STATUS_CHART_COLOR`), không đánh theo thứ hạng trong mảng.
  const statusSlices: DonutSlice[] = (stats?.by_status ?? [])
    .filter((s) => s.value > 0)
    .map((s) => ({
      label: s.label || SEAL_STATUS_LABELS[s.key ?? 0] || '—',
      value: s.value,
      color: SEAL_STATUS_CHART_COLOR[s.key ?? 0] ?? 'var(--chart-neutral)',
    }))

  return (
    <PageContainer>
      <PageHeader
        title="Tổng quan Duyệt dấu"
        //  Khổ hẹp: ẩn câu giới thiệu; cụm nút ba hàng — ngày · Danh sách yêu cầu đóng dấu (cả hàng, nhãn
        //  dài) · (Hiển thị | Tạo yêu cầu). GIỮ CHỮ trên mọi nút: bản rút còn biểu tượng bị hỏi "nút
        //  này là gì" ngay lượt đầu (duoc-CR-806, 10/12/2026). Thứ tự hàng đặt bằng `order`.
        description={
          <span className="max-md:hidden">
            Theo dõi tình trạng trình ký, tiến độ thẩm định và số lượng đóng dấu chứng từ toàn hệ
            thống.
          </span>
        }
        actions={
          <div className="flex flex-wrap items-center gap-2 max-md:w-full">
            <DateRangePicker
              className="max-md:order-1 max-md:w-full"
              from={reportRange.from}
              to={reportRange.to}
              placeholder="Khoảng thời gian…"
              onChange={(from, to) => setReportRange({ from, to })}
            />
            {menuKeys.length > 0 && (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="outline" className="max-md:order-3 max-md:flex-1">
                    <SlidersHorizontal className="mr-1.5 size-4" />
                    Hiển thị
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-56">
                  <DropdownMenuLabel>Bố cục trang tổng quan</DropdownMenuLabel>
                  <DropdownMenuSeparator />
                  {menuKeys.map((k) => (
                    <DropdownMenuCheckboxItem
                      key={k}
                      checked={!hidden.has(k)}
                      onSelect={(e) => e.preventDefault()}
                      onCheckedChange={() => toggle(k)}
                    >
                      {BLOCK_LABELS[k]}
                    </DropdownMenuCheckboxItem>
                  ))}
                </DropdownMenuContent>
              </DropdownMenu>
            )}
            <Button asChild variant="outline" className="max-md:order-2 max-md:w-full">
              <Link to={appRoutes.approvalSeal.requests}>
                <List className="mr-1.5 size-4" />
                {/*  Ghi ĐỦ "Danh sách yêu cầu đóng dấu" — "Danh sách" / "Tất cả yêu cầu" đều bị hỏi lại
                     "danh sách gì" (duoc-CR-806). Mở đúng màn của mục menu "Yêu cầu đóng dấu". */}
                Danh sách yêu cầu đóng dấu
              </Link>
            </Button>
            {can('seal_request', 'create') && (
              <Button asChild className="bg-primary hover:bg-primary/90 max-md:order-4 max-md:flex-1">
                <Link to={appRoutes.approvalSeal.new}>
                  <Plus className="mr-1.5 size-4" />
                  Tạo yêu cầu
                </Link>
              </Button>
            )}
          </div>
        }
      />

      {/* ── 1. Dải thẻ KPI Metrics đa chiều ───────────────────────────────── */}
      {/*  Hai cột ngay từ điện thoại (bản cũ một cột: năm ô xếp dọc dài cả màn hình); ô lẻ cuối giãn
           hết hàng cho khỏi hở một ô trống. Năm ô một hàng từ `lg` (duoc-CR-806). */}
      <div className="mb-4 grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-5 max-lg:[&>*:last-child:nth-child(odd)]:col-span-2">
        {/* Phiếu của tôi */}
        <StatCard
          icon={Stamp}
          label="Phiếu của tôi"
          value={mineTotal}
          hint={`${mineByStatus[SEAL_STATUS.pending] ?? 0} chờ duyệt · ${mineByStatus[SEAL_STATUS.completed] ?? 0} đã đóng dấu`}
          loading={isLoading}
          to={requestsRoute}
        />

        {/* Chờ tôi duyệt (TBP) */}
        {approve && (
          <StatCard
            icon={ClipboardCheck}
            label="Chờ tôi duyệt"
            value={approve.pending}
            hint={approve.pending > 0 ? 'Hồ sơ cần thẩm định ngay' : 'Không có việc tồn'}
            tone={approve.pending > 0 ? 'warning' : undefined}
            loading={isLoading}
            to={withStatus(SEAL_STATUS.pending)}
          />
        )}

        {/* Chờ văn thư đóng dấu */}
        {clerk ? (
          <StatCard
            icon={Clock}
            label="Chờ đóng dấu"
            value={clerk.to_stamp}
            hint={clerk.to_stamp > 0 ? 'Đã duyệt, chờ dập dấu' : 'Không tồn đọng'}
            tone={clerk.to_stamp > 0 ? 'warning' : undefined}
            loading={isLoading}
            to={withStatus(SEAL_STATUS.approved)}
          />
        ) : (
          <StatCard
            icon={Clock}
            label="Chờ duyệt của tôi"
            value={mineByStatus[SEAL_STATUS.pending] ?? 0}
            hint="Đang chờ TBP phê duyệt"
            loading={isLoading}
            to={withStatus(SEAL_STATUS.pending)}
          />
        )}

        {/* Đã đóng dấu hoàn tất */}
        <StatCard
          icon={CheckCircle2}
          label="Đã hoàn thành"
          value={
            clerk ? clerk.completed : (mineByStatus[SEAL_STATUS.completed] ?? completedStatsCount)
          }
          hint={clerk ? 'Văn thư đã đóng dấu' : 'Đã đóng dấu bàn giao'}
          loading={isLoading}
          to={withStatus(SEAL_STATUS.completed)}
        />

        {/* Tổng hồ sơ trong kỳ hoặc Bị từ chối */}
        {(mineByStatus[SEAL_STATUS.rejected] ?? 0) > 0 ? (
          <StatCard
            icon={AlertCircle}
            label="Bị từ chối / Trả lại"
            value={
              (mineByStatus[SEAL_STATUS.rejected] ?? 0) + (mineByStatus[SEAL_STATUS.returned] ?? 0)
            }
            hint="Cần xem lý do & hiệu chỉnh"
            tone="danger"
            loading={isLoading}
            to={withStatus(SEAL_STATUS.rejected)}
          />
        ) : (
          <StatCard
            icon={Building2}
            label="Tổng lưu lượng"
            value={totalStatsCount || mineTotal}
            hint={hasRange ? 'Theo khoảng ngày đã chọn' : 'Toàn thời gian'}
            loading={isLoading}
            to={requestsRoute}
          />
        )}
      </div>

      {/* ── 2. Thân trang: HAI CỘT XẾP DỌC ĐỘC LẬP (duoc-CR-806, 10/12/2026) ──────────────
           Bản cũ xếp theo HÀNG (hàng đợi | hàng đợi, biểu đồ | bánh, danh mục | văn thư): hai thẻ
           cùng hàng mà một cao một thấp là hở một mảng trắng dưới thẻ thấp — đúng chỗ người dùng
           chê "layout". Nay mỗi cột tự cao theo nội dung của nó:
           - Trái (rộng): việc phải làm (hàng đợi + phiếu của tôi) rồi xu hướng theo tháng.
           - Phải (380px): cơ cấu trạng thái, theo công ty, danh mục con dấu + văn thư.
           Khổ hẹp: một cột, trái trước phải sau — việc cần làm luôn lên đầu. */}
      {(() => {
        const left: ReactNode[] = [...queueCards]
        if (shows('trend') && stats) {
          left.push(
            <ChartCard
              key="trend"
              title="Xu hướng yêu cầu theo tháng"
              description={
                hasRange
                  ? 'Khối lượng phiếu phát sinh theo khoảng thời gian đã chọn'
                  : 'Khối lượng phát sinh 12 tháng gần nhất'
              }
              loading={isLoading}
              isEmpty={stats.trend.every((p) => p.value === 0)}
              emptyLabel="Chưa phát sinh phiếu trong khoảng thời gian này."
            >
              {/*  Không còn đứng cùng hàng với thẻ bánh nên không phải kéo cao 340 cho bằng nữa. */}
              <ColumnChart data={stats.trend} height={260} formatValue={(v) => String(v)} />
            </ChartCard>,
          )
        }
        const right: ReactNode[] = []
        if (shows('status') && stats) {
          right.push(
            <ChartCard
              key="status"
              title="Cơ cấu theo trạng thái"
              description={
                hasRange
                  ? 'Tỷ lệ trạng thái trong khoảng đã chọn'
                  : 'Tỷ lệ trạng thái toàn bộ yêu cầu'
              }
              loading={isLoading}
              isEmpty={statusSlices.length === 0}
              emptyLabel="Không có dữ liệu trạng thái."
            >
              <DonutChart data={statusSlices} centerLabel="phiếu" formatValue={(v) => String(v)} />
            </ChartCard>,
          )
        }
        if (shows('company') && stats) {
          right.push(
            <ChartCard
              key="company"
              title="Khối lượng theo Công ty / Pháp nhân"
              description={
                hasRange
                  ? 'Số lượt đóng dấu cho từng pháp nhân trong khoảng đã chọn'
                  : 'Số lượt đóng dấu cho từng pháp nhân trực thuộc tập đoàn'
              }
              loading={isLoading}
              isEmpty={stats.by_company.length === 0}
              emptyLabel="Chưa có dữ liệu theo công ty."
            >
              <BarList items={stats.by_company.map((c) => ({ label: c.name, value: c.value }))} />
            </ChartCard>,
          )
        }
        if (shows('directory')) {
          //  Trong cột 380px hai khối danh mục / văn thư phải xếp dọc (`lg:grid-cols-1`); dưới `lg`
          //  trang một cột rộng nên vẫn chia đôi như cũ.
          right.push(<SealDirectoryGlanceCard key="directory" className="lg:grid-cols-1" />)
        }
        if (left.length === 0 && right.length === 0) return null
        const twoColumns = left.length > 0 && right.length > 0
        return (
          <div
            className={cn(
              'mb-4 grid items-start gap-4',
              twoColumns && 'lg:grid-cols-[minmax(0,1fr)_380px]',
            )}
          >
            {left.length > 0 && <div className="flex min-w-0 flex-col gap-4">{left}</div>}
            {right.length > 0 && <div className="flex min-w-0 flex-col gap-4">{right}</div>}
          </div>
        )
      })()}
    </PageContainer>
  )
}
