import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { formatDate } from '@/shared/utils/format-date'
import { contractTypeLabel } from '../config/contract-type-options'
import { useContracts } from '../hooks/use-contracts'
import { useMarkSupplierContracts } from '../hooks/use-processor-docs'
import type { Contract } from '../types/contract'
import type { Supplier } from '../types/supplier'
import { ContractExpiryCell, DaysLeftCell, ProcessingChip } from './expiry-cells'
import { SupplierContractCard } from './supplier-contract-card'

/** Dòng nhắc liệt kê tối đa chừng này số hợp đồng trong hộp hỏi lại; còn lại ghi *và N hợp đồng khác*. */
const MARK_PREVIEW_LIMIT = 50

/** Giá trị duy nhất trong danh sách; rỗng hoặc lẫn nhiều giá trị thì trả `undefined`. */
function getOnlyValue<V>(values: V[] | undefined): V | undefined {
  const unique = new Set(values)
  return unique.size === 1 ? values?.[0] : undefined
}

/**
 * Hợp đồng đã ký với một nhà cung cấp.
 *
 * Lọc theo `party_code` chứ không theo tên: tên pháp lý đổi là mất sạch hợp đồng
 * cũ, còn mã NCC là khóa duy nhất toàn hệ.
 */
export function SupplierContractsTable({ supplier }: { supplier: Supplier }) {
  const supplierCode = supplier.code
  const navigate = useNavigate()
  const { can } = usePermission()
  const canRead = can('contract', 'read')

  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data, isLoading, isError, refetch } = useContracts(
    { party_code: supplierCode, page, page_size: pageSize },
    { enabled: canRead && Boolean(supplierCode) },
  )

  const openCreate = () => {
    const query = new URLSearchParams({ supplier_id: String(supplier.id), party_code: supplierCode, party_name: supplier.name ?? '' })
    //  Hợp đồng cũ đang thấy cùng một công ty ký / một loại thì điền sẵn; lẫn nhiều giá trị thì để người dùng tự chọn, không đoán.
    const companyId = getOnlyValue(data?.items.map((c) => c.company_id))
    const contractType = getOnlyValue(data?.items.map((c) => c.contract_type))
    if (companyId) query.set('company_id', String(companyId))
    if (contractType) query.set('contract_type', contractType)
    void navigate(`${appRoutes.production.contractNew}?${query.toString()}`)
  }

  // Hợp đồng chỉ lưu `company_id`; đổi ra tên bằng danh mục pháp nhân.
  const { data: companies } = useCompanies(
    { page_size: 200, is_active: true },
    { enabled: canRead && can('company', 'read') },
  )
  const companyNames = useMemo(() => {
    const map = new Map<number, string>()
    for (const company of companies?.items ?? []) {
      map.set(company.id, company.short_name || company.name)
    }
    return map
  }, [companies?.items])

  const columns = useMemo<DataTableColumn<Contract>[]>(
    () => [
      {
        key: 'code',
        header: 'Số hợp đồng',
        width: 140,
        hideable: false,
        defaultPinned: true,
        cell: (c) => (
          <span className="inline-flex flex-wrap items-center gap-1.5">
            <span className="font-semibold text-primary">{c.code || '—'}</span>
            {c.is_processing && <ProcessingChip />}
          </span>
        ),
      },
      {
        key: 'title',
        header: 'Tên hợp đồng',
        width: 188,
        wrap: true,
        hideable: false,
        cell: (c) => c.title || '—',
      },
      {
        key: 'contract_type',
        header: 'Loại',
        width: 112,
        wrap: true,
        cell: (c) => contractTypeLabel(c.contract_type) || '—',
      },
      {
        key: 'company_id',
        header: 'Công ty ký',
        width: 134,
        wrap: true,
        cell: (c) => companyNames.get(c.company_id) || '—',
      },
      {
        key: 'start_date',
        header: 'Ngày ký',
        width: 120,
        defaultHidden: true,
        cell: (c) => formatDate(c.start_date) || '—',
      },
      {
        key: 'end_date',
        header: 'Ngày hết hạn',
        width: 126,
        //  Số ngày còn lại nằm ngay dưới ngày hết hạn để bảng vừa màn 13 inch (duoc-CR-884).
        cell: (c) => (
          <>
            <span className="block">{formatDate(c.end_date) || '—'}</span>
            <span className="block text-xs">
              <DaysLeftCell days={c.days_left} state={c.is_processing ? (c.processor_expiry ?? null) : undefined} />
            </span>
          </>
        ),
      },
      { key: 'expiry', header: 'Hiệu lực', width: 122, cell: (c) => <ContractExpiryCell contract={c} /> },
      {
        key: 'signed',
        header: 'Đã ký',
        width: 110,
        defaultHidden: true,
        cell: (c) => (
          <Badge variant={c.signed ? 'default' : 'secondary'}>
            {c.signed ? 'Đã ký' : 'Chưa ký'}
          </Badge>
        ),
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 110,
        wrap: true,
        cell: (c) => c.status_label || c.status || '—',
      },
      { key: 'note', header: 'Ghi chú', width: 240, wrap: true, defaultHidden: true, cell: (c) => c.note || '—' },
    ],
    [companyNames],
  )

  if (!canRead) {
    return (
      <Card className="p-10 text-center text-sm text-muted-foreground">
        Tài khoản của bạn chưa được cấp quyền đọc danh mục Hợp đồng.
      </Card>
    )
  }

  return (
    //  Khổ điện thoại bỏ khung ngoài: danh sách thẻ đã có viền riêng, giữ cả hai là khung lồng khung.
    <Card className="space-y-3 p-4 max-md:rounded-none max-md:border-0 max-md:bg-transparent max-md:p-0 max-md:shadow-none">
      {supplier.is_processor && <UnmarkedProcessingReminder supplier={supplier} />}
      <DataTable
        toolbarEnd={
          can('contract', 'create') && (
            <Button type="button" onClick={openCreate}>
              <Plus />
              Thêm hợp đồng
            </Button>
          )
        }
        idColumn={false}
        columns={columns}
        rows={data?.items}
        getRowId={(c) => c.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        onRowClick={(c) => navigate(appRoutes.production.contractDetail(c.id))}
        storageKey="production.supplier.contracts-v2"
        //  duoc-CR-858: khổ điện thoại hiện thẻ thay bảng 10 cột.
        mobileCard={(c) => <SupplierContractCard contract={c} companyName={companyNames.get(c.company_id)} />}
        emptyMessage="Chưa có hợp đồng nào với nhà cung cấp này."
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'hợp đồng',
        }}
      />
    </Card>
  )
}

/**
 * Dòng nhắc *Có N hợp đồng của nơi này chưa đánh dấu hợp đồng gia công* kèm nút *Đánh dấu cả N* (bao-CR-818, phase-02
 * mục 3.2). Chỉ ở nơi gia công; nút cần `supplier_license.write` (đường máy chủ gác đúng khóa đó).
 */
function UnmarkedProcessingReminder({ supplier }: { supplier: Supplier }) {
  const { can } = usePermission()
  const { data } = useContracts(
    //  Khớp ĐÚNG điều kiện của đường *Đánh dấu cả N* (`contract_flag_service`): bên ký là nhà cung cấp và mã trùng
    //  nguyên văn. Param trần `party_code=` là LIKE, mã NCC001 sẽ đếm lẫn NCC0011 (rà cụm 2, N5).
    {
      party_type: 'supplier',
      party_code__eq: supplier.code,
      is_processing: 'false',
      page_size: MARK_PREVIEW_LIMIT,
    },
    { enabled: Boolean(supplier.code) },
  )
  const mark = useMarkSupplierContracts(supplier.id)
  const count = data?.total ?? 0
  if (count === 0) return null

  const onMark = async () => {
    const codes = (data?.items ?? []).map((c) => c.code).filter(Boolean)
    const rest = count - codes.length
    const ok = await confirm({
      title: `Đánh dấu ${count} hợp đồng gia công?`,
      message: `${codes.join(', ')}${rest > 0 ? ` và ${rest} hợp đồng khác` : ''}. Các hợp đồng này sẽ được nhắc hạn theo ngưỡng của hợp đồng gia công.`,
      confirmLabel: `Đánh dấu cả ${count}`,
      tone: 'default',
    })
    if (ok) mark.mutate()
  }

  return (
    <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200">
      <span>Có {count} hợp đồng của nơi này chưa đánh dấu hợp đồng gia công.</span>
      {can('supplier_license', 'write') && (
        <Button type="button" size="sm" variant="outline" disabled={mark.isPending} onClick={onMark}>
          Đánh dấu cả {count}
        </Button>
      )}
    </div>
  )
}
