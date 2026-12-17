import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { useLegalNameProducts } from '../hooks/use-legal-names'
import type { Product } from '../types/product'
import { LegalProductLinkDialog } from './legal-product-link-dialog'
import { PRODUCT_TAB_PRIMARY_BUTTON_CLASS } from './product-tab-header-style'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'

/**
 * Tab *Mã đang gắn* của trang một tên (phase 03 mục 3.7): bảng phân trang TẠI MÁY CHỦ (`GET /api/products?legal_name_id=`, đủ sáu loại mã).
 * Bấm dòng mở trang mã ở tab Pháp lý. Nút *Gắn thêm mã* gác `legal_name.write`. Tab chỉ tải khi mở (`enabled`).
 * Khung `ProductTabSection` kiểu tab bảng: nút chính nằm ở `toolbarEnd`, cùng MỘT hàng với Tải lại và Cột (không đứng lẻ một hàng riêng).
 */
export function LegalNameProductsTable({ legalNameId, legalName, active }: { legalNameId: number; legalName: string; active: boolean }) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [linking, setLinking] = useState(false)
  const { data, isLoading, isError, refetch } = useLegalNameProducts(legalNameId, page, pageSize, active && can('product', 'read'))

  const columns = useMemo<DataTableColumn<Product>[]>(
    () => [
      { key: 'code', header: 'Mã', width: 140, hideable: false, cell: (p) => p.code },
      { key: 'name', header: 'Tên hàng', width: 320, wrap: true, cell: (p) => p.name },
      { key: 'item_role', header: 'Loại mã', width: 150, cell: (p) => p.item_role_label },
      { key: 'legal_status', header: 'Trạng thái pháp lý (người phụ trách đặt)', width: 280, cell: (p) => p.legal_status_label },
    ],
    [],
  )
  if (!can('product', 'read')) return <ProductTabSection><ProductTabMessage>Bạn chưa được cấp quyền xem danh mục mã.</ProductTabMessage></ProductTabSection>

  return (
    <ProductTabSection>
      <DataTable
        toolbarEnd={can('legal_name', 'write') && (
          <Button type="button" size="sm" className={PRODUCT_TAB_PRIMARY_BUTTON_CLASS} onClick={() => setLinking(true)}>
            <Plus className="size-4" />
            Gắn thêm mã
          </Button>
        )}
        columns={columns}
        rows={data?.items}
        getRowId={(p) => p.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => void refetch()}
        onRowClick={(p) => void navigate(`${appRoutes.production.productDetail(p.id)}?tab=legal`)}
        emptyMessage="Chưa có mã nào mang tên này."
        mobileCard={(p) => (
          <div className="space-y-0.5">
            <div className="font-medium">{p.code}</div>
            <div className="text-sm">{p.name}</div>
            <div className="text-xs text-muted-foreground">{p.item_role_label} · {p.legal_status_label}</div>
          </div>
        )}
        pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange: setPage, onPageSizeChange: (s) => { setPageSize(s); setPage(1) }, unitLabel: 'mã' }}
      />
      {linking && <LegalProductLinkDialog legalNameId={legalNameId} legalName={legalName} onClose={() => setLinking(false)} />}
    </ProductTabSection>
  )
}
