import { appRoutes } from '@/shared/constants/app-routes'
import { CUSTOMER_GROUP } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { CUSTOMER_API } from '../api/customer-api'
import type { Customer } from '../types/customer'

const groupOptions = CUSTOMER_GROUP.map((o) => ({ value: o.value, label: o.label }))

/**
 * Danh sách khách hàng (kế hoạch 261207 P8). Thêm và sửa ở trang riêng (sổ `/ui` C-02) vì khách có bảng liên hệ, bảng địa
 * chỉ giao và tab đơn hàng — không dùng biểu mẫu CRUD chung. Chỉ cột bày đúng giá trị lưu mới bật xếp (luật xếp cột
 * duoc-CR-744): Nhóm / Loại / Người phụ trách / Công ty bày nhãn hay tên nên không xếp theo mã số.
 */
export const CUSTOMER_CRUD_CONFIG: CrudConfig<Customer> = {
  entity: 'customer',
  title: 'Khách hàng',
  description: 'Đại lý, chuỗi, khách lẻ và thương hiệu nội bộ đặt thành phẩm. Nhân viên kinh doanh thấy khách mình phụ trách.',
  unitLabel: 'khách hàng',
  apiPath: CUSTOMER_API,
  storageKey: 'customer.customers',
  listRoute: appRoutes.customer.customers,
  createRoute: appRoutes.customer.customerNew,
  detailRoute: (id) => appRoutes.customer.customerDetail(id),
  searchParam: 'search',
  searchPlaceholder: 'Tìm mã, tên, mã số thuế, điện thoại…',
  quickFilters: [{ key: 'customer_group', label: 'Nhóm khách', type: 'select', options: groupOptions }],
  getItemName: (r) => `${r.code} — ${r.name}`,
  columns: [
    {
      key: 'code',
      header: 'Mã',
      width: 110,
      sortable: true,
      hideable: false,
      defaultPinned: true,
      cell: (r) => <span className="font-semibold text-primary">{r.code}</span>,
    },
    { key: 'name', header: 'Tên khách hàng', width: 260, sortable: true, hideable: false, wrap: true, cell: (r) => r.name },
    { key: 'customer_group', header: 'Nhóm', width: 150, cell: (r) => r.customer_group_label || '' },
    { key: 'customer_type', header: 'Loại', width: 100, cell: (r) => r.customer_type_label || '' },
    { key: 'tax_code', header: 'Mã số thuế', width: 130, sortable: true, cell: (r) => r.tax_code },
    { key: 'phone', header: 'Điện thoại', width: 130, sortable: true, cell: (r) => r.phone },
    { key: 'owner_name', header: 'Người phụ trách', width: 170, cell: (r) => r.owner_name || '' },
    { key: 'company_name', header: 'Công ty', width: 180, cell: (r) => r.company_name || '' },
    {
      key: 'is_active',
      header: 'Đang dùng',
      width: 110,
      align: 'center',
      sortable: true,
      cell: (r) =>
        r.is_active ? <Badge variant="secondary">Đang dùng</Badge> : <Badge variant="outline">Ngưng dùng</Badge>,
    },
  ],
  formFields: [],
}
