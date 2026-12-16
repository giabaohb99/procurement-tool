import { Link } from 'react-router-dom'

import type { DataTableColumn } from '@/shared/data-table'
import { formatDateTime } from '@/shared/utils/format-date'
import { SupplierCodeStatusBadge } from '../components/supplier-code-status-badge'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { SupplierCodeFactorText } from '../components/supplier-code-factor-text'
import { supplierCodeProductHref } from '../utils/supplier-code-links'

interface ColumnOptions {
  /** Màn Mã nhà cung cấp (mọi mã, B13): thêm cột Mã của mình + Tên, bỏ cột Mặc định. Tab của một mã: không có hai cột đó. Cả hai có Trạng thái và Người duyệt. */
  scope: 'product' | 'list'
  /** Ô thao tác cuối dòng (menu), chỉ tab truyền. */
  actionsCell?: (pair: ProductSupplierCode) => React.ReactNode
}

const dash = <span>—</span>

/**
 * Hàm dựng cột dùng chung cho tab Mã nhà cung cấp và màn Duyệt (B13 ở `supplier-code-list-page.tsx`). Khóa `sortKey` trùng khóa xếp của
 * backend (`supplier_code`, `supplier_item_code`, `supplier_item_name`, `product_code`, `stock_condition`, `status`,
 * `conversion_factor`, `updated_at`). Cột tick chọn do nơi gọi chèn thêm đầu bảng.
 */
export function buildSupplierCodeColumns({ scope, actionsCell }: ColumnOptions): DataTableColumn<ProductSupplierCode>[] {
  const cols: DataTableColumn<ProductSupplierCode>[] = [
    {
      key: 'supplier_code',
      header: 'Nhà cung cấp',
      width: 200,
      hideable: false,
      sortable: true,
      wrap: true,
      cell: (p) => (
        <span>
          <span className="font-medium">{p.supplier_code}</span>
          {p.supplier_name && <span className="text-muted-foreground"> · {p.supplier_name}</span>}
        </span>
      ),
    },
    { key: 'supplier_item_code', header: 'Mã bên họ', width: 140, sortable: true, cell: (p) => p.supplier_item_code || dash },
    { key: 'supplier_item_name', header: 'Tên bên họ', width: 180, sortable: true, wrap: true, cell: (p) => p.supplier_item_name || dash },
  ]
  if (scope === 'list') {
    cols.push(
      {
        key: 'product_code',
        header: 'Mã của mình',
        width: 140,
        sortable: true,
        cell: (p) => (
          <Link
            to={supplierCodeProductHref(p)}
            className="font-medium text-primary hover:underline"
            onClick={(event) => event.stopPropagation()}
          >
            {p.product_code}
          </Link>
        ),
      },
      { key: 'product_name', header: 'Tên mã của mình', width: 200, wrap: true, cell: (p) => p.product_name || dash },
    )
  }
  cols.push(
    {
      key: 'conversion_factor',
      header: 'Quy đổi',
      width: 210,
      sortable: true,
      wrap: true,
      cell: (p) => <SupplierCodeFactorText theirUnit={p.supplier_unit_name} factor={p.conversion_factor} stockUnit={p.stock_unit_name} />,
    },
    { key: 'stock_condition', header: 'Tình trạng', width: 110, sortable: true, cell: (p) => p.stock_condition_label || dash },
  )
  cols.push({ key: 'status', header: 'Trạng thái', width: 120, sortable: true, cell: (p) => <SupplierCodeStatusBadge pair={p} /> })
  if (scope === 'product') {
    cols.push({ key: 'is_default', header: 'Mặc định', width: 100, cell: (p) => (p.is_default ? 'có' : dash) })
  }
  cols.push({ key: 'approved_by_name', header: 'Người duyệt', width: 150, cell: (p) => p.approved_by_name || dash })
  cols.push({
    key: 'updated_at',
    header: 'Ngày sửa',
    width: 140,
    sortable: true,
    sortDescFirst: true,
    defaultHidden: scope === 'product',
    cell: (p) => (p.updated_at ? formatDateTime(p.updated_at) : dash),
  })
  if (actionsCell) {
    cols.push({ key: 'actions', header: 'Thao tác', width: 96, align: 'center', hideable: false, stickyRight: true, cell: actionsCell })
  }
  return cols
}
