import { BookCheck, CircleCheck, CircleX, FolderTree, Hash, ShieldAlert } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { WAREHOUSE_TYPE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { PLAIN_CODE_RULE, type CrudConfig, type CrudRecord } from '@/shared/crud'
import { StockDocCreateMenu } from '../components/stock-doc-create-menu'
import { StockDocTable } from '../components/stock-doc-table'
import { WarehouseChildrenTable } from '../components/warehouse-children-table'
import { WarehouseLedgerTab } from '../components/warehouse-ledger-tab'
import {
  StockLedgerSwitchField,
  WarehouseCompanyField,
  WarehouseParentField,
  WarehouseSupplierField,
} from '../components/warehouse-ref-fields'
import { WarehouseKeepersTab } from '../components/warehouse-keepers-tab'
import { WarehouseStockTab } from '../components/warehouse-stock-tab'
import type { Warehouse } from '../types/warehouse'
import { WAREHOUSE_COLUMNS } from './warehouse-columns'

//  bao-CR-810 phần A (N7): Đang vận chuyển, Kho cảng là kho hệ thống do máy tạo, không chọn tay (máy chủ cũng từ chối).
const SYSTEM_WAREHOUSE_TYPES: readonly number[] = [WAREHOUSE_TYPE_CODE.TRANSIT, WAREHOUSE_TYPE_CODE.PORT]
const WAREHOUSE_TYPE_OPTIONS = WAREHOUSE_TYPE.filter((option) => !SYSTEM_WAREHOUSE_TYPES.includes(Number(option.value))).map(
  (option) => ({ value: option.value, label: option.label }),
)

/** Ô chọn tham chiếu của biểu mẫu: số dương là id, còn lại (rỗng, 0, mảng mặc định của ô tự vẽ) là chưa chọn. */
function toRefId(value: unknown): number | null {
  const num = Number(value)
  return Number.isFinite(num) && num > 0 ? num : null
}

/**
 * Chuẩn hóa kiểu trước khi gửi: ô chọn tĩnh trả CHUỖI (`'2'`), ô tự vẽ có thể còn giá trị mặc định của khung — máy chủ
 * khai `int` / `int | None` nên gửi đúng kiểu số hoặc `null`.
 */
function buildWarehousePayload(payload: CrudRecord): CrudRecord {
  const isGroup = Boolean(payload.is_group)
  return {
    ...payload,
    warehouse_type: Number(payload.warehouse_type) || 0,
    parent_id: toRefId(payload.parent_id),
    company_id: toRefId(payload.company_id),
    supplier_id: toRefId(payload.supplier_id),
    is_group: isGroup,
    is_defect: isGroup ? false : Boolean(payload.is_defect),
    //  Mã liên kết: gọn khoảng trắng quanh từng mã, bỏ mã rỗng (người gõ "A, ,B," thì lưu "A,B").
    alias: String(payload.alias ?? '')
      .split(',')
      .map((code) => code.trim())
      .filter(Boolean)
      .join(','),
    //  Kho tổng không dùng sổ kho (máy chủ chặn): bật *là kho tổng* thì tự tắt cờ sổ kho — ô đó đã ẩn nên người dùng không
    //  thấy để tự tắt.
    uses_stock_ledger: isGroup ? false : Boolean(payload.uses_stock_ledger),
  }
}

export const WAREHOUSE_CRUD_CONFIG: CrudConfig<Warehouse> = {
  entity: 'warehouse',
  title: 'Danh mục Kho',
  unitLabel: 'kho',
  apiPath: '/api/warehouses',
  storageKey: 'inventory.warehouses',
  //  Bốn tab là BẢNG rộng (tồn, phiếu, sổ giao dịch, kho con) — bóp còn 1024px là cụt cột, cùng lý do màn Nhà cung cấp.
  detailMaxWidth: 'max-w-none',
  listRoute: appRoutes.inventory.warehouses,
  detailRoute: (id) => appRoutes.inventory.warehouseDetail(id),
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên kho…',
  //  Máy chủ lọc thẳng theo cột (whitelist `make_crud_router` của kho): số so khớp đúng, `is_*` đọc true/false.
  quickFilters: [
    { key: 'warehouse_type', label: 'Loại kho', type: 'select', options: WAREHOUSE_TYPE_OPTIONS },
    {
      key: 'is_group',
      label: 'Kho tổng',
      type: 'select',
      options: [
        { value: 'true', label: 'Chỉ kho tổng' },
        { value: 'false', label: 'Chỉ kho con, kho lẻ' },
      ],
    },
    {
      key: 'is_active',
      label: 'Trạng thái',
      type: 'select',
      options: [
        { value: 'true', label: 'Đang dùng' },
        { value: 'false', label: 'Ngừng dùng' },
      ],
    },
  ],
  getItemName: (w) => `${w.name} (${w.code})`,
  deleteWarning: 'Dữ liệu tồn kho và chứng từ liên quan đến kho này có thể bị ảnh hưởng.',
  buildPayload: buildWarehousePayload,
  //  Ô chọn kho của Phiếu kho, Tồn kho đọc danh mục qua khóa riêng (đủ cột sổ kho): bật sổ kho ở đây xong phải thấy ngay.
  alsoInvalidate: [queryKeys.inventory.stockWarehouses(), queryKeys.inventory.warehouses()],
  formSections: {
    'Liên hệ': 'Nơi giao nhận hàng thực tế và người nhận.',
    'Sổ kho sản xuất': 'Loại kho, kho tổng và cờ sổ kho sản xuất quyết định kho này có lập được phiếu kho hay không.',
  },
  chips: (w) => [
    ...(w.code ? [{ icon: Hash, text: w.code, tone: 'code' as const }] : []),
    ...(w.is_group ? [{ icon: FolderTree, text: 'Kho tổng', tone: 'muted' as const }] : []),
    ...(w.is_defect ? [{ icon: ShieldAlert, text: 'Kho lỗi', tone: 'muted' as const }] : []),
    ...(w.uses_stock_ledger ? [{ icon: BookCheck, text: 'Dùng sổ kho sản xuất', tone: 'ok' as const }] : []),
    {
      icon: w.is_active ? CircleCheck : CircleX,
      text: w.is_active ? 'Đang dùng' : 'Ngừng / Ẩn',
      tone: w.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: WAREHOUSE_COLUMNS,
  filterConfig: {
    fields: [
      { name: 'code', label: 'Mã kho', type: 'text' },
      { name: 'name', label: 'Tên kho', type: 'text' },
      { name: 'warehouse_type', label: 'Loại kho', type: 'select', options: WAREHOUSE_TYPE_OPTIONS },
      {
        name: 'is_group',
        label: 'Là kho tổng',
        type: 'select',
        options: [
          { value: 'true', label: 'Là kho tổng' },
          { value: 'false', label: 'Kho thường' },
        ],
      },
      {
        name: 'is_active',
        label: 'Trạng thái',
        type: 'select',
        options: [
          { value: 'true', label: 'Đang dùng' },
          { value: 'false', label: 'Ngừng / Ẩn' },
        ],
      },
    ],
  },
  formFields: [
    {
      name: 'code',
      label: 'Mã kho',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      section: 'Thông tin chung',
      placeholder: 'VD: KHOHN, NLDEGO',
      pattern: PLAIN_CODE_RULE,
      hint: 'Chỉ chữ không dấu và số viết liền, không dấu gạch, không khoảng trắng. Mã dùng khi import/export và khi chọn kho nhập ở dòng hàng. Không thể sửa sau khi tạo.',
    },
    {
      name: 'name',
      label: 'Tên kho',
      type: 'text',
      required: true,
      section: 'Thông tin chung',
      placeholder: 'VD: Kho Tổng Hà Nội, Kho Nhà máy',
      hint: 'Tên đầy đủ, hiện trên đơn mua hàng và phiếu nhập kho.',
    },
    {
      name: 'is_active',
      label: 'Trạng thái hoạt động',
      type: 'switch',
      section: 'Thông tin chung',
      defaultValue: true,
      hint: 'Ngừng dùng sẽ ẩn khỏi ô chọn kho; dữ liệu cũ vẫn giữ nguyên.',
    },
    { name: 'note', label: 'Ghi chú', type: 'textarea', section: 'Thông tin chung', fullWidth: true },
    //  bao-CR-810 — mười ô của Kho sản xuất (mục 9 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`). Luật kiểm nằm ở
    //  máy chủ (`catalog/warehouse_rules.py`): kho tổng không bật sổ kho, kho đã có phiếu không thành kho tổng...
    {
      name: 'warehouse_type',
      label: 'Loại kho',
      type: 'select',
      section: 'Sổ kho sản xuất',
      options: WAREHOUSE_TYPE_OPTIONS,
      defaultValue: WAREHOUSE_TYPE_CODE.UNSET,
      hint: 'Đang vận chuyển và Kho cảng là kho hệ thống do máy tạo, không chọn ở đây.',
    },
    {
      name: 'is_group',
      label: 'Là kho tổng',
      type: 'switch',
      section: 'Sổ kho sản xuất',
      defaultValue: false,
      hint: 'Kho tổng chỉ để gom các kho con khi xem tồn; không lập phiếu thẳng vào kho tổng.',
    },
    {
      name: 'parent_id',
      label: 'Thuộc kho tổng',
      type: 'custom',
      section: 'Sổ kho sản xuất',
      defaultValue: null,
      render: (ctx) => <WarehouseParentField {...ctx} />,
    },
    {
      name: 'uses_stock_ledger',
      label: 'Dùng sổ kho sản xuất',
      type: 'custom',
      section: 'Sổ kho sản xuất',
      defaultValue: false,
      //  Kho tổng không bật sổ kho (máy chủ chặn) — ẩn hẳn cho đỡ bấm rồi ăn lỗi.
      showWhen: (values) => !values.is_group,
      render: (ctx) => <StockLedgerSwitchField {...ctx} />,
    },
    {
      name: 'company_id',
      label: 'Công ty',
      type: 'custom',
      section: 'Sổ kho sản xuất',
      defaultValue: null,
      render: (ctx) => <WarehouseCompanyField {...ctx} />,
    },
    {
      name: 'supplier_id',
      label: 'Nơi gia công',
      type: 'custom',
      section: 'Sổ kho sản xuất',
      defaultValue: null,
      //  Chỉ có nghĩa với kho tại nơi gia công; kho cũ đã khai thì vẫn hiện để còn gỡ được.
      showWhen: (values) =>
        Number(values.warehouse_type) === WAREHOUSE_TYPE_CODE.PROCESSOR || toRefId(values.supplier_id) !== null,
      render: (ctx) => <WarehouseSupplierField {...ctx} />,
    },
    {
      //  bao-CR-810 (tài liệu Kho 03 mục 3): mỗi nơi gia công một kho thường và một kho lỗi cùng kho tổng.
      name: 'is_defect',
      label: 'Là kho lỗi',
      type: 'switch',
      section: 'Sổ kho sản xuất',
      defaultValue: false,
      showWhen: (values) => !values.is_group,
      hint: 'Hàng lỗi khi nhận nhập vào kho này. Đặt kho lỗi cùng kho tổng với kho thường để thủ kho được gợi ý khi ghi lần nhận.',
    },
    {
      name: 'alias',
      label: 'Mã liên kết',
      type: 'text',
      section: 'Sổ kho sản xuất',
      placeholder: 'VD: KHOHN-CU, Kho HN',
      hint: 'Các mã cũ hoặc tên gọi khác của kho, cách nhau dấu phẩy. Dùng để nhận ra kho khi đọc tệp nhập, form cũ.',
    },
    {
      name: 'misa_code',
      label: 'Mã kho bên kế toán',
      type: 'text',
      section: 'Sổ kho sản xuất',
      placeholder: 'Mã kho trên phần mềm kế toán',
      hint: 'Dùng khi xuất bảng kê gửi kế toán.',
    },
    { name: 'contact_name', label: 'Người nhận hàng', type: 'text', section: 'Liên hệ' },
    { name: 'contact_phone', label: 'Điện thoại', type: 'text', section: 'Liên hệ' },
    {
      name: 'address',
      label: 'Địa chỉ kho',
      type: 'textarea',
      section: 'Liên hệ',
      fullWidth: true,
      placeholder: 'Địa chỉ thực tế nhận/giao hàng…',
      hint: 'Nơi giao hàng thực tế, hiện trên đơn mua hàng gửi nhà cung cấp.',
    },
  ],
  //  Mỗi tab tự gác quyền đọc của dữ liệu nó mượn (`showWhen`): thiếu quyền thì tab không hiện, không dựng rồi ăn 403.
  //  Lịch sử thao tác đã nằm dưới biểu mẫu ở tab Thông tin (khung chung tự gắn). Không có tab Tệp đính kèm: kho chưa có
  //  trong sổ tệp đính kèm của máy chủ (`core/file_registry.py`).
  tabs: [
    {
      //  Kho chưa bật sổ kho vẫn có tab (dẫn sang tồn theo Thu mua) nên quyền tùy loại kho.
      key: 'stock',
      label: 'Tồn kho',
      showWhen: (w, can) => (w.is_group || w.uses_stock_ledger ? can('stock', 'read') : can('inventory', 'read')),
      render: (w) => <WarehouseStockTab warehouse={w} />,
    },
    {
      //  Kho tổng không có phiếu (máy chủ lọc đúng kho, không cộng kho con); kho chưa bật sổ kho không lập được phiếu.
      key: 'docs',
      label: 'Phiếu kho',
      showWhen: (w, can) => !w.is_group && Boolean(w.uses_stock_ledger) && can('stock_doc', 'read'),
      render: (w) => (
        <StockDocTable
          warehouseId={w.id}
          paramPrefix="docs."
          storageKey="inventory.warehouse-tab.docs"
          toolbarExtra={<StockDocCreateMenu warehouse={w} label="Lập phiếu" />}
        />
      ),
    },
    {
      key: 'ledger',
      label: 'Sổ giao dịch',
      showWhen: (w, can) => Boolean(w.is_group || w.uses_stock_ledger) && can('stock', 'read'),
      render: (w) => <WarehouseLedgerTab warehouseId={w.id} />,
    },
    {
      //  bao-CR-810 (tài liệu Kho 03 mục 4.1): ai được giao kho này ở màn Nhận hàng theo ĐMH. Gán người là việc phân quyền
      //  nên gác `role.read` (thêm, gỡ cần `role.write`, tab tự gác bên trong).
      key: 'keepers',
      label: 'Thủ kho',
      showWhen: (_w, can) => can('role', 'read'),
      render: (w) => <WarehouseKeepersTab warehouse={w} />,
    },
    {
      key: 'children',
      label: 'Kho con',
      showWhen: (w) => Boolean(w.is_group),
      render: (w) => <WarehouseChildrenTable parentId={w.id} />,
    },
  ],
}
