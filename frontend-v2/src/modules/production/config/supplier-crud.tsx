import { Building2, CircleCheck, CircleX, Hash, Percent, Receipt, Truck } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { SUPPLIER_LEGAL_TYPE } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { ratioToPercentInput } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import { formatPercent } from '@/shared/utils/format-money'
import { PurchaseHistoryTable } from '../components/purchase-history-table'
import { SupplierContractsTable } from '../components/supplier-contracts-table'
import { SupplierFilesTab } from '../components/supplier-files-tab'
import { ProcessorFlagButton } from '../components/processor-flag-button'
import { SupplierLicensesTab } from '../components/supplier-licenses-tab'
import { SupplierListCard } from '../components/supplier-list-card'
import { showLicensesTab } from '../utils/processor-documents'
import { SupplierPayablesPanel } from '../components/supplier-payables-panel'
import { SupplierSurveysPanel } from '../components/supplier-surveys-panel'
import { SUPPLIER_TYPE_LABELS, type Supplier } from '../types/supplier'

/**
 * Tư cách pháp lý của bên bán. B-03: cột lưu MÃ tiếng Anh, bộ mã sinh từ
 * `backend/app/core/status_codes.py` — không khai lại tay ở đây.
 */
const LEGAL_TYPE_OPTIONS = SUPPLIER_LEGAL_TYPE.map(({ value, label }) => ({ value, label }))

/**
 * Hình thức thanh toán — danh sách CỐ ĐỊNH, không phải danh mục trong CSDL.
 * Giá trị lưu chính là chuỗi hiển thị, nên sửa chữ ở đây là lệch dữ liệu cũ.
 */
const PAYMENT_TERMS_OPTIONS = [
  'Công nợ 60 ngày',
  'Công nợ 30 ngày',
  'Công nợ 20 ngày',
  'Công nợ 15 ngày',
  'Thanh toán 100% khi nhận hàng',
  'Thanh toán trước khi giao hàng',
  'Thanh toán 7 ngày sau khi nhận hàng',
].map((value) => ({ value, label: value }))

const SUPPLIER_TYPE_OPTIONS = (Object.keys(SUPPLIER_TYPE_LABELS) as Supplier['supplier_type'][]).map(
  (value) => ({ value, label: SUPPLIER_TYPE_LABELS[value] }),
)

export const SUPPLIER_CRUD_CONFIG: CrudConfig<Supplier> = {
  entity: 'supplier',
  title: 'Nhà cung cấp',
  unitLabel: 'nhà cung cấp',
  apiPath: '/api/suppliers',
  storageKey: 'production.suppliers',
  //  Bốn trong năm tab là BẢNG (hợp đồng, công nợ, lịch sử mua hàng, khảo sát).
  detailMaxWidth: 'max-w-none',
  listRoute: appRoutes.production.suppliers,
  createRoute: appRoutes.production.supplierNew,
  detailRoute: (id) => appRoutes.production.supplierDetail(id),
  // Backend không có tham số `search` cho NCC; whitelist FILTERABLE có `name` nên
  // ô tìm nhanh chạy thẳng vào bộ lọc LIKE của tên pháp lý.
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên pháp lý…',
  quickFilters: [
    {
      key: 'supplier_type',
      label: 'Vai trò',
      type: 'select',
      options: [
        { value: 'goods', label: 'NCC hàng hóa' },
        { value: 'transport', label: 'Đơn vị vận chuyển' },
      ],
    },
    {
      key: 'is_active',
      label: 'Trạng thái',
      type: 'select',
      options: [
        { value: 'true', label: 'Đang giao dịch' },
        { value: 'false', label: 'Ngừng giao dịch' },
      ],
    },
    {
      //  bao-CR-818: máy chủ đã nhận `is_processor` (duoc-CR-809), màn chưa có ô.
      key: 'is_processor',
      label: 'Nơi gia công',
      type: 'select',
      options: [
        { value: 'true', label: 'Là nơi gia công' },
        { value: 'false', label: 'Không phải nơi gia công' },
      ],
    },
  ],
  renderDetailActions: (s) => <ProcessorFlagButton supplier={s} />,
  //  duoc-CR-855: khổ điện thoại hiện THẺ thay bảng 11 cột, thanh công cụ gọn và ô Xếp theo, cùng kiểu màn Sản phẩm (duoc-CR-833).
  mobileCard: (s) => <SupplierListCard supplier={s} />,
  mobileSort: true,
  mobileToolbar: true,
  getItemName: (s) => `${s.name} (${s.code})`,
  deleteWarning:
    'Đơn mua hàng, hợp đồng, công nợ và phiếu khảo sát cũ đang gắn với mã nhà cung cấp này. Xóa rồi thì các phiếu đó mất tên nhà cung cấp. Muốn ngừng làm ăn với họ thì tắt "Đang giao dịch" thay vì xóa.',
  chips: (s) => [
    ...(s.code ? [{ icon: Hash, text: s.code, tone: 'code' as const }] : []),
    {
      icon: s.supplier_type === 'transport' ? Truck : Building2,
      text: SUPPLIER_TYPE_LABELS[s.supplier_type] ?? s.supplier_type,
    },
    ...(s.tax_code ? [{ icon: Receipt, text: `MST: ${s.tax_code}` }] : []),
    { icon: Percent, text: `VAT ${formatPercent(ratioToPercentInput(s.vat))}` },
    {
      icon: s.is_active ? CircleCheck : CircleX,
      text: s.is_active ? 'Đang giao dịch' : 'Ngừng giao dịch',
      tone: s.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: [
    {
      key: 'code',
      header: 'Tên viết tắt',
      width: 150,
      sortable: true,
      hideable: false,
      defaultPinned: true,
      cell: (s) => <span className="font-semibold text-primary">{s.code}</span>,
    },
    {
      key: 'name',
      header: 'Tên pháp lý',
      width: 300,
      sortable: true,
      wrap: true,
      hideable: false,
      cell: (s) => <span className="font-medium">{s.name}</span>,
    },
    {
      key: 'supplier_type',
      header: 'Vai trò',
      width: 180,
      sortable: true,
      cell: (s) => SUPPLIER_TYPE_LABELS[s.supplier_type] ?? s.supplier_type,
    },
    { key: 'tax_code', header: 'Mã số thuế', width: 140, cell: (s) => s.tax_code },
    { key: 'contact_person', header: 'Người liên hệ', width: 180, cell: (s) => s.contact_person },
    { key: 'phone', header: 'Điện thoại', width: 140, cell: (s) => s.phone },
    {
      key: 'payment_terms',
      header: 'Hình thức thanh toán',
      width: 220,
      wrap: true,
      cell: (s) => s.payment_terms,
    },
    {
      key: 'vat',
      header: 'VAT',
      width: 100,
      sortable: true,
      align: 'right',
      // `vat` lưu dạng TỈ LỆ (0.08) — nhân 100 rồi mới định dạng, đừng đọc thẳng.
      cell: (s) => <span className="tabular-nums">{formatPercent(ratioToPercentInput(s.vat))}</span>,
    },
    {
      key: 'address',
      header: 'Địa chỉ',
      width: 300,
      wrap: true,
      defaultHidden: true,
      cell: (s) => s.address,
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 140,
      cell: (s) => (
        <Badge variant={s.is_active ? 'default' : 'secondary'}>
          {s.is_active ? 'Đang giao dịch' : 'Ngừng'}
        </Badge>
      ),
    },
    {
      // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (s) => formatDateTime(s.updated_at) || '',
    },
  ],
  filterConfig: {
    // Chỉ khai được đúng những cột nằm trong FILTERABLE của backend
    // (`supplier/service.py`); thêm cột ngoài danh sách đó thì tham số bị bỏ qua
    // im lặng và người dùng tưởng bộ lọc hỏng.
    fields: [
      { name: 'code', label: 'Tên viết tắt', type: 'text' },
      { name: 'name', label: 'Tên pháp lý', type: 'text' },
      { name: 'tax_code', label: 'Mã số thuế', type: 'text' },
      {
        name: 'supplier_type',
        label: 'Vai trò cung cấp',
        type: 'select',
        options: SUPPLIER_TYPE_OPTIONS,
      },
      {
        name: 'is_active',
        label: 'Trạng thái',
        type: 'select',
        options: [
          { value: 'true', label: 'Đang giao dịch' },
          { value: 'false', label: 'Ngừng giao dịch' },
        ],
      },
      { name: 'is_processor', label: 'Nơi gia công', type: 'boolean' },
      { name: 'is_internal', label: 'Nhà máy nội bộ', type: 'boolean' },
    ],
  },
  formFields: [
    {
      name: 'code',
      label: 'Tên viết tắt',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      placeholder: 'VD: ABC, TANTIEN…',
      hint: 'Mã định danh duy nhất của nhà cung cấp. Không sửa được sau khi tạo vì hợp đồng, công nợ và khảo sát đều nối theo mã này.',
    },
    {
      name: 'supplier_type',
      label: 'Vai trò cung cấp',
      type: 'select',
      required: true,
      options: SUPPLIER_TYPE_OPTIONS,
      defaultValue: 'goods',
      placeholder: 'Chọn vai trò',
    },
    {
      name: 'name',
      label: 'Tên pháp lý',
      type: 'text',
      required: true,
      fullWidth: true,
      placeholder: 'Tên công ty / cá nhân theo giấy tờ…',
    },
    {
      name: 'legal_type',
      label: 'Tư cách pháp lý',
      type: 'select',
      options: LEGAL_TYPE_OPTIONS,
      placeholder: 'Chọn tư cách pháp lý',
    },
    {
      name: 'tax_code',
      label: 'Mã số thuế',
      type: 'text',
      placeholder: 'VD: 0312345678',
    },
    {
      name: 'contact_person',
      label: 'Người liên hệ',
      type: 'text',
      placeholder: 'Tên người đại diện liên hệ…',
    },
    {
      name: 'phone',
      label: 'Điện thoại',
      type: 'text',
      placeholder: 'Số điện thoại liên hệ…',
    },
    {
      name: 'address',
      label: 'Địa chỉ',
      type: 'textarea',
      fullWidth: true,
      placeholder: 'Địa chỉ trụ sở / kho bãi…',
    },
    {
      name: 'vat',
      fitColumn: true,
      label: 'VAT mặc định',
      type: 'percent',
      // Khai theo DẠNG LƯU: 0.08 = 8%. Form tự đổi sang phần trăm khi hiển thị.
      defaultValue: 0.08,
      hint: 'Thuế suất tự điền vào dòng hàng khi chọn nhà cung cấp này trong Đơn mua hàng. Nhập theo phần trăm, từ 0 đến dưới 100.',
    },
    {
      name: 'payment_terms',
      label: 'Hình thức thanh toán',
      type: 'select',
      fullWidth: true,
      options: PAYMENT_TERMS_OPTIONS,
      placeholder: 'Chọn hình thức thanh toán',
    },
    // bao-CR-321 — điều khoản in trên Đơn đặt hàng (mục 2 và mục 5 "Thỏa thuận khác").
    // Để trống thì bản in dùng mặc định cũ; Đơn mua hàng chép ba ô này lúc chọn NCC.
    {
      name: 'inspection_days',
      fitColumn: true,
      label: 'Số ngày kiểm tra hàng',
      type: 'number',
      defaultValue: 0,
      placeholder: '15',
      hint: 'Mục 5 bản in: "Bên mua kiểm tra hàng trong vòng N ngày". 0 = dùng mặc định 15 ngày.',
    },
    {
      name: 'return_days',
      fitColumn: true,
      label: 'Số ngày thu hồi / đổi trả',
      type: 'number',
      defaultValue: 0,
      placeholder: '7',
      hint: 'Mục 5 bản in: "Bên bán phải thu hồi, đổi trả trong vòng N ngày". 0 = dùng mặc định 07 ngày.',
    },
    {
      name: 'invoice_deadline',
      label: 'Thời gian nhận hóa đơn',
      type: 'text',
      fullWidth: true,
      placeholder: 'Chậm nhất 24h kể từ khi nhận hàng',
      hint: 'Mục 2 bản in. Để trống thì in "Chậm nhất 24h kể từ khi nhận hàng".',
    },
    {
      name: 'bank_account_name',
      label: 'Tên tài khoản thụ hưởng',
      type: 'text',
      placeholder: 'Tên chủ tài khoản trên sao kê…',
    },
    {
      name: 'bank_account',
      label: 'Số tài khoản',
      type: 'text',
      placeholder: 'Số tài khoản giao dịch…',
    },
    {
      name: 'bank_name',
      label: 'Ngân hàng & chi nhánh',
      type: 'text',
      fullWidth: true,
      placeholder: 'VD: Vietcombank - CN Tân Bình',
    },
    {
      name: 'is_active',
      label: 'Đang giao dịch',
      type: 'switch',
      defaultValue: true,
      hint: 'Tắt sẽ ẩn khỏi ô chọn nhà cung cấp khi lập chứng từ mới; chứng từ cũ giữ nguyên.',
    },
    {
      name: 'is_processor',
      label: 'Nơi gia công',
      type: 'switch',
      defaultValue: false,
      hint: 'Bật để nhắc hạn hợp đồng, giấy phép và kiểm khi chọn nơi gia công trên đơn.',
    },
    {
      //  duoc-CR-915: máy chủ, nhãn và ô lọc có sẵn cờ này (duoc-CR-809) nhưng biểu mẫu thiếu ô bật.
      name: 'is_internal',
      label: 'Nhà máy nội bộ',
      type: 'switch',
      defaultValue: false,
      hint: 'Nhà máy của công ty mình. Bật sẽ ẩn khỏi ô chọn nhà cung cấp khi lập Đơn mua hàng và Yêu cầu thanh toán.',
    },
  ],
  tabs: [
    {
      key: 'contracts',
      label: 'Hợp đồng',
      render: (supplier) => <SupplierContractsTable supplier={supplier} />,
    },
    {
      key: 'licenses',
      label: 'Giấy phép',
      render: (supplier) => <SupplierLicensesTab supplier={supplier} />,
      showWhen: showLicensesTab,
    },
    {
      key: 'payables',
      label: 'Công nợ & Đánh giá',
      render: (supplier) => <SupplierPayablesPanel supplier={supplier} />,
    },
    {
      key: 'purchase-history',
      label: 'Lịch sử mua hàng',
      render: (supplier) => <PurchaseHistoryTable supplierCode={supplier.code} />,
    },
    {
      key: 'surveys',
      label: 'Khảo sát của NCC',
      render: (supplier) => <SupplierSurveysPanel supplier={supplier} />,
    },
    {
      key: 'files',
      label: 'Tệp đính kèm',
      render: (supplier) => <SupplierFilesTab supplierId={supplier.id} />,
    },
  ],
}
