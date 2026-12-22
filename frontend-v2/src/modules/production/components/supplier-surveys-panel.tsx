import { RotateCw } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { LineApproveBadge } from '@/modules/procurement/components/document-status-badge'
import { SURVEY_APPROVE_OPTIONS } from '@/modules/procurement/types/survey-detail'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Card } from '@/shared/ui/card'
import { Button } from '@/shared/ui/button'
import { SearchField } from '@/shared/ui/search-field'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { Tabs, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { useSupplierSurveys } from '../hooks/use-supplier-surveys'
import type { Supplier } from '../types/supplier'
import type { SupplierSurveyLine, SupplierSurveyProductLine } from '../types/supplier-survey'
import { SupplierSurveyCard, SupplierSurveyProductCard } from './supplier-survey-cards'
import { SURVEY_APPROVE_ALL, filterSurveyLines } from '../utils/supplier-survey-filter'

type SubTab = 'ncc' | 'sp'

/**
 * Tab "Khảo sát của NCC" trên trang chi tiết nhà cung cấp.
 *
 * Hai bảng con dùng CHUNG một bộ lọc (trạng thái duyệt + từ khóa): người dùng
 * đang truy một đợt khảo sát nên đổi tab mà bộ lọc reset thì phải gõ lại.
 */
export function SupplierSurveysPanel({ supplier }: { supplier: Supplier }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canRead = can('survey', 'read')

  const [subTab, setSubTab] = useState<SubTab>('ncc')
  const [approve, setApprove] = useState<string>(SURVEY_APPROVE_ALL)
  const [keyword, setKeyword] = useState('')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data, isLoading, isError, isFetching, refetch } = useSupplierSurveys(
    { taxCode: supplier.tax_code, supplierCode: supplier.code },
    { enabled: canRead },
  )

  const supplierLines = useMemo(
    () =>
      filterSurveyLines(data?.supplier_lines ?? [], keyword, approve, (line) => [
        line.survey_code,
        line.supplier_code,
        line.supplier_name,
        line.tax_code,
        line.contact_person,
        line.contact_phone,
      ]),
    [data?.supplier_lines, keyword, approve],
  )

  const productLines = useMemo(
    () =>
      filterSurveyLines(data?.product_lines ?? [], keyword, approve, (line) => [
        line.survey_code,
        line.internal_code,
        line.product_name,
        line.quote_unit,
      ]),
    [data?.product_lines, keyword, approve],
  )

  const supplierColumns = useMemo<DataTableColumn<SupplierSurveyLine>[]>(
    () => [
      {
        key: 'survey_code',
        header: 'Mã phiếu',
        width: 150,
        hideable: false,
        defaultPinned: true,
        cell: (line) => (
          <span className="font-semibold text-primary">{line.survey_code || '—'}</span>
        ),
      },
      {
        key: 'contact_date',
        header: 'Ngày liên hệ',
        width: 130,
        cell: (line) => formatDate(line.contact_date) || '—',
      },
      { key: 'supplier_code', header: 'NCC (viết tắt)', width: 150, cell: (l) => l.supplier_code },
      {
        key: 'supplier_name',
        header: 'Tên pháp lý',
        width: 280,
        wrap: true,
        cell: (l) => l.supplier_name,
      },
      { key: 'tax_code', header: 'Mã số thuế', width: 140, cell: (l) => l.tax_code },
      { key: 'contact_person', header: 'Người liên hệ', width: 180, cell: (l) => l.contact_person },
      { key: 'contact_phone', header: 'Điện thoại', width: 140, cell: (l) => l.contact_phone },
      {
        key: 'line_approve',
        header: 'Duyệt',
        width: 140,
        cell: (l) => <LineApproveBadge status={l.line_approve} />,
      },
      { key: 'note', header: 'Ghi chú', width: 240, wrap: true, defaultHidden: true, cell: (l) => l.note },
    ],
    [],
  )

  const productColumns = useMemo<DataTableColumn<SupplierSurveyProductLine>[]>(
    () => [
      {
        key: 'survey_code',
        header: 'Mã phiếu',
        width: 150,
        hideable: false,
        defaultPinned: true,
        cell: (line) => (
          <span className="font-semibold text-primary">{line.survey_code || '—'}</span>
        ),
      },
      { key: 'internal_code', header: 'Mã hàng', width: 150, cell: (l) => l.internal_code },
      {
        key: 'product_name',
        header: 'Tên sản phẩm',
        width: 300,
        wrap: true,
        cell: (l) => l.product_name,
      },
      { key: 'quote_unit', header: 'ĐVT báo giá', width: 130, cell: (l) => l.quote_unit },
      {
        key: 'price_by_volume',
        header: 'Giá theo sản lượng',
        width: 170,
        align: 'right',
        // Đơn giá giữ tới 4 số lẻ (xem `format-money.ts`) — làm tròn tới đồng ở
        // đây là báo giá lệch so với phiếu khảo sát gốc.
        cell: (l) => <span className="tabular-nums">{formatUnitPrice(l.price_by_volume)}</span>,
      },
      {
        key: 'moq',
        header: 'MOQ',
        width: 120,
        align: 'right',
        cell: (l) => <span className="tabular-nums">{formatQuantity(l.moq)}</span>,
      },
      {
        key: 'line_approve',
        header: 'Duyệt',
        width: 140,
        cell: (l) => <LineApproveBadge status={l.line_approve} />,
      },
      { key: 'note', header: 'Ghi chú', width: 240, wrap: true, defaultHidden: true, cell: (l) => l.note },
    ],
    [],
  )

  if (!canRead) {
    return (
      <Card className="p-10 text-center text-sm text-muted-foreground">
        Tài khoản của bạn chưa được cấp quyền đọc Phiếu khảo sát.
      </Card>
    )
  }

  function resetPage() {
    setPage(1)
  }

  const openSurvey = (surveyId: number) => {
    if (surveyId > 0) navigate(appRoutes.procurement.surveyDetail(surveyId))
  }

  const searchField = (
    <SearchField
      value={keyword}
      onChange={(next) => {
        setKeyword(next)
        resetPage()
      }}
      placeholder="Tìm mã phiếu, tên, mã hàng…"
      placeholderShort="Tìm…"
      className="h-9"
    />
  )

  const approveSelect = (triggerClassName: string, allLabel: string) => (
    <Select
      value={approve}
      onValueChange={(next) => {
        setApprove(next)
        resetPage()
      }}
    >
      <SelectTrigger className={triggerClassName} aria-label="Trạng thái duyệt">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={SURVEY_APPROVE_ALL}>{allLabel}</SelectItem>
        {SURVEY_APPROVE_OPTIONS.map((option) => (
          <SelectItem key={option} value={option}>
            {option}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  const toolbar = (
    <div className="flex flex-wrap items-center gap-3">
      {approveSelect('h-9 w-48', 'Tất cả trạng thái')}
      <div className="flex w-72">{searchField}</div>
    </div>
  )

  //  Khổ điện thoại: ô tìm, trạng thái và Tải lại nằm MỘT hàng (duoc-CR-858).
  const mobileToolbar = (
    <div className="flex items-center gap-2">
      {searchField}
      {approveSelect('h-9 w-32 shrink-0 text-[13px]', 'Tất cả')}
      <Button
        type="button"
        variant="outline"
        size="icon"
        className="size-9 shrink-0"
        aria-label="Tải lại dữ liệu"
        disabled={isFetching}
        onClick={() => void refetch()}
      >
        <RotateCw className={cn('size-4', isFetching && 'animate-spin')} aria-hidden />
      </Button>
    </div>
  )

  const paginate = <T,>(rows: T[]) => rows.slice((page - 1) * pageSize, page * pageSize)

  const pagination = (total: number) => ({
    page,
    pageSize,
    total,
    onPageChange: setPage,
    onPageSizeChange: (size: number) => {
      setPageSize(size)
      resetPage()
    },
    unitLabel: 'dòng',
  })

  //  Bảng con: bộ lọc nằm ở state cục bộ chứ không lên URL, nên phải tự khai —
  //  nút "Xóa lọc" mặc định của DataTable chỉ biết dọn URL. `subTab` KHÔNG bị
  //  dọn theo: nó chia tập dữ liệu chứ không lọc.
  const filtersActive = keyword !== '' || approve !== SURVEY_APPROVE_ALL

  function resetFilters() {
    setKeyword('')
    setApprove(SURVEY_APPROVE_ALL)
    resetPage()
  }

  const emptyMessage = filtersActive
    ? 'Không có dòng khảo sát nào khớp bộ lọc.'
    : subTab === 'ncc'
      ? 'Chưa có dòng khảo sát nhà cung cấp nào.'
      : 'Chưa có dòng khảo sát sản phẩm nào.'

  //  Không có dòng nào ở CẢ hai nhóm: một câu là đủ, không bày bộ lọc và bảng trống. Đếm trên dữ liệu gốc, không theo bộ lọc.
  if (data && !isError && data.supplier_lines.length + data.product_lines.length === 0) {
    return (
      <Card className="px-4 py-10 text-center text-sm text-muted-foreground">
        Nhà cung cấp này chưa xuất hiện trong phiếu khảo sát nào.
      </Card>
    )
  }

  return (
    <div className="space-y-4 max-md:space-y-3">
      <Tabs
        value={subTab}
        onValueChange={(next) => {
          setSubTab(next as SubTab)
          resetPage()
        }}
      >
        <TabsList className="max-md:w-full max-md:border">
          <TabsTrigger value="ncc">Nhà cung cấp ({supplierLines.length})</TabsTrigger>
          <TabsTrigger value="sp">Sản phẩm ({productLines.length})</TabsTrigger>
        </TabsList>
      </Tabs>

      {/*
        Hai bảng KHÔNG nằm trong `TabsContent`: chúng dùng chung state phân trang
        và bộ lọc, để Radix tự tháo lắp nội dung thì đổi tab là bố cục cột đã nhớ
        bị dựng lại từ đầu.
      */}
      {/*  Khổ điện thoại bỏ khung ngoài: danh sách thẻ đã có viền riêng, giữ cả hai là khung lồng khung. */}
      <Card className="p-4 max-md:rounded-none max-md:border-0 max-md:bg-transparent max-md:p-0 max-md:shadow-none">
        {subTab === 'ncc' ? (
          <DataTable
            toolbar={toolbar}
            mobileToolbar={mobileToolbar}
            mobileCard={(l) => <SupplierSurveyCard line={l} />}
            columns={supplierColumns}
            rows={isLoading ? undefined : paginate(supplierLines)}
            getRowId={(l) => l.line_id}
            isLoading={isLoading}
            isError={isError}
            onRefresh={() => refetch()}
            onRowClick={(l) => openSurvey(l.survey_id)}
            filtersActive={filtersActive}
            onResetFilters={resetFilters}
            storageKey="production.supplier.surveys.ncc"
            emptyMessage={emptyMessage}
            pagination={pagination(supplierLines.length)}
          />
        ) : (
          <DataTable
            toolbar={toolbar}
            mobileToolbar={mobileToolbar}
            mobileCard={(l) => <SupplierSurveyProductCard line={l} />}
            columns={productColumns}
            rows={isLoading ? undefined : paginate(productLines)}
            getRowId={(l) => l.line_id}
            isLoading={isLoading}
            isError={isError}
            onRefresh={() => refetch()}
            onRowClick={(l) => openSurvey(l.survey_id)}
            filtersActive={filtersActive}
            onResetFilters={resetFilters}
            storageKey="production.supplier.surveys.sp"
            emptyMessage={emptyMessage}
            pagination={pagination(productLines.length)}
          />
        )}
      </Card>
    </div>
  )
}
