import { appRoutes } from '@/shared/constants/app-routes'
import { UNIT_CATEGORY, UNIT_CATEGORY_CODE } from '@/shared/constants/statuses'
import { PLAIN_CODE_RULE, type CrudConfig } from '@/shared/crud'
import { formatDateTime } from '@/shared/utils/format-date'
import { ActiveStateBadge } from '../components/active-state-badge'
import { ActiveSwitchField } from '../components/active-switch-field'
import { UnitBaseField, UnitFactorField } from '../components/unit-conversion-fields'
import { UnitDetailHero } from '../components/unit-detail-hero'
import { UnitDetailRelated } from '../components/unit-detail-related'
import { UnitListCard } from '../components/unit-list-card'
import type { Unit } from '../types/unit'
import { buildUnitPayload, isPhysicalCategory } from '../utils/unit-conversion-form'
import { getUnitConversionText } from '../utils/unit-display'

const UNIT_CATEGORY_OPTIONS = [...UNIT_CATEGORY.slice(1), UNIT_CATEGORY[0]].map((o) => ({ value: o.value, label: o.label }))
const blank = <span className="text-muted-foreground/60">—</span>

export const UNIT_CRUD_CONFIG: CrudConfig<Unit> = {
  entity: 'unit',
  title: 'Đơn vị tính',
  unitLabel: 'đơn vị tính',
  apiPath: '/api/units',
  storageKey: 'production.units',
  listRoute: appRoutes.production.units,
  detailRoute: (id) => appRoutes.production.unitDetail(id),
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên đơn vị…',
  quickFilters: [
    //  *Chưa phân nhóm* (0) để cuối danh sách; ở điện thoại ô chọn nhóm luôn hiện ngoài tờ Bộ lọc.
    { key: 'category', label: 'Nhóm', type: 'select', mobilePinned: true, options: UNIT_CATEGORY_OPTIONS },
    {
      key: 'is_active',
      label: 'Trạng thái',
      type: 'select',
      options: [
        { value: 'true', label: 'Đang dùng' },
        { value: 'false', label: 'Ngừng / Ẩn' },
      ],
    },
  ],
  getItemName: (u) => `${u.name} (${u.code})`,
  deleteWarning: 'Dữ liệu sản phẩm và chứng từ sử dụng đơn vị tính này có thể bị ảnh hưởng.',
  //  Trang chi tiết (duoc-CR-868): tên, nhóm, quy đổi và ô nhập trong một khung; cột phải (điện thoại: bên dưới) là thông tin, quy đổi, lịch sử.
  detailMaxWidth: 'max-w-none',
  extraBeside: true,
  hideIdentityCard: true,
  hideActivity: true,
  renderFormHeader: (u) => <UnitDetailHero unit={u} />,
  renderExtra: (u) => <UnitDetailRelated unit={u} />,
  //  Khổ điện thoại (duoc-CR-867): thẻ có nhóm, quy đổi và thanh công cụ gọn như màn Sản phẩm; bảng 5 cột bị cắt mất trạng thái.
  mobileCard: (u) => <UnitListCard unit={u} />,
  mobileSort: true,
  mobileToolbar: true,
  mobileStickyFooter: true,
  columns: [
    {
      key: 'code',
      header: 'Mã ĐVT',
      width: 140,
      sortable: true,
      hideable: false,
      cell: (u) => <span className="font-semibold text-primary">{u.code}</span>,
    },
    {
      key: 'name',
      header: 'Tên ĐVT',
      width: 200,
      sortable: true,
      hideable: false,
      cell: (u) => <span className="font-medium">{u.name}</span>,
    },
    //  Hai cột không cho xếp: nhãn nhóm xếp theo chữ khác thứ tự mã, câu quy đổi là chữ ghép (luật xếp cột mục 8).
    {
      key: 'category',
      header: 'Nhóm',
      width: 140,
      cell: (u) => UNIT_CATEGORY.find((o) => o.value === String(u.category ?? 0))?.label ?? blank,
    },
    {
      key: 'conversion',
      header: 'Quy đổi',
      width: 220,
      cell: (u) => getUnitConversionText(u) || (u.must_be_whole ? 'Chỉ số nguyên' : blank),
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 140,
      sortable: true,
      cell: (u) => <ActiveStateBadge active={u.is_active} />,
    },
    {
      // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (u) => formatDateTime(u.updated_at) || '',
    },
  ],
  filterConfig: {
    fields: [
      { name: 'code', label: 'Mã ĐVT', type: 'text' },
      { name: 'name', label: 'Tên ĐVT', type: 'text' },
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
  buildPayload: buildUnitPayload,
  formFields: [
    {
      name: 'code',
      label: 'Mã ĐVT',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      placeholder: 'VD: CAI, THUNG, KG, MET',
      pattern: PLAIN_CODE_RULE,
      hint: 'Chữ không dấu và số, viết liền. Không sửa được sau khi tạo.',
    },
    {
      name: 'name',
      label: 'Tên ĐVT',
      type: 'text',
      required: true,
      placeholder: 'VD: Cái, Thùng, Kg, Mét',
      hint: 'Hiện ở ô chọn đơn vị trên chứng từ.',
    },
    //  duoc-CR-915: bốn ô quy đổi. Hệ số và gốc chỉ có nghĩa ở nhóm khối lượng, thể tích, chiều dài, diện tích; đơn vị gốc thì hệ số luôn là 1.
    {
      name: 'category',
      label: 'Nhóm',
      type: 'select',
      defaultValue: UNIT_CATEGORY_CODE.UNCATEGORIZED,
      options: UNIT_CATEGORY_OPTIONS,
      hint: 'Chỉ các đơn vị cùng nhóm mới quy đổi được cho nhau.',
    },
    {
      name: 'factor_to_base',
      label: 'Hệ số quy đổi',
      type: 'custom',
      fitColumn: true,
      defaultValue: null,
      showWhen: (v) => isPhysicalCategory(v.category) && !v.is_base,
      render: (ctx) => <UnitFactorField {...ctx} />,
    },
    {
      name: 'is_base',
      label: 'Là đơn vị gốc',
      type: 'custom',
      defaultValue: false,
      showWhen: (v) => isPhysicalCategory(v.category),
      render: (ctx) => <UnitBaseField {...ctx} />,
    },
    {
      name: 'must_be_whole',
      label: 'Chỉ nhập số nguyên',
      type: 'custom',
      defaultValue: false,
      render: (ctx) => <ActiveSwitchField {...ctx} label="Chỉ nhập số nguyên" hint="Dùng cho thứ đếm nguyên cái như cái, chai, thùng." />,
    },
    {
      name: 'is_active',
      label: 'Trạng thái hoạt động',
      type: 'custom',
      defaultValue: true,
      render: (ctx) => <ActiveSwitchField {...ctx} hint="Tắt thì ẩn khỏi ô chọn đơn vị, dữ liệu cũ giữ nguyên." />,
    },
  ],
}
