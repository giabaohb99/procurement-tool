import { appRoutes } from '@/shared/constants/app-routes'
import { PLAIN_CODE_RULE, type CrudConfig } from '@/shared/crud'
import { formatDateTime } from '@/shared/utils/format-date'
import { ActiveStateBadge } from '../components/active-state-badge'
import { ActiveSwitchField } from '../components/active-switch-field'
import { ApplyDateField } from '../components/apply-date-field'
import { ItemGroupDetailHero } from '../components/item-group-detail-hero'
import { ItemGroupDetailRelated } from '../components/item-group-detail-related'
import { ItemGroupListCard } from '../components/item-group-list-card'
import type { ItemGroup } from '../types/item-group'
import { formatApplyDate } from '../utils/apply-date'

export const ITEM_GROUP_CRUD_CONFIG: CrudConfig<ItemGroup> = {
  entity: 'item_group',
  title: 'Phân loại hàng',
  unitLabel: 'phân loại',
  apiPath: '/api/item-groups',
  storageKey: 'production.item-groups',
  listRoute: appRoutes.production.itemGroups,
  detailRoute: (id) => appRoutes.production.itemGroupDetail(id),
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên phân loại…',
  quickFilters: [
    {
      key: 'is_active',
      label: 'Trạng thái',
      type: 'select',
      mobilePinned: true,
      options: [
        { value: 'true', label: 'Đang dùng' },
        { value: 'false', label: 'Ngừng / Ẩn' },
      ],
    },
  ],
  getItemName: (ig) => ig.name + (ig.code ? ` (${ig.code})` : ''),
  deleteWarning: 'Dữ liệu sản phẩm và đơn hàng thuộc phân loại này có thể bị ảnh hưởng.',
  //  Khổ điện thoại (duoc-CR-869): thẻ có hai mốc ngày quy định và thanh công cụ gọn; bảng cũ bị cắt mất đúng hai cột đó.
  mobileCard: (ig) => <ItemGroupListCard group={ig} />,
  mobileSort: true,
  mobileToolbar: true,
  mobileStickyFooter: true,
  //  Trang chi tiết (duoc-CR-869): cùng bố cục với Đơn vị tính, cột phải (điện thoại: bên dưới) là sản phẩm thuộc phân loại và lịch sử.
  detailMaxWidth: 'max-w-none',
  extraBeside: true,
  hideIdentityCard: true,
  hideActivity: true,
  renderFormHeader: (ig) => <ItemGroupDetailHero group={ig} />,
  renderExtra: (ig) => <ItemGroupDetailRelated group={ig} />,
  columns: [
    {
      key: 'code',
      header: 'Mã',
      width: 90,
      sortable: true,
      cell: (ig) => <span className="font-semibold text-primary">{ig.code || '—'}</span>,
    },
    {
      key: 'name',
      header: 'Phân loại',
      width: 220,
      sortable: true,
      hideable: false,
      cell: (ig) => <span className="font-medium">{ig.name}</span>,
    },
    {
      key: 'std_days',
      header: 'Ngày QĐ (sẵn hàng)',
      width: 160,
      cell: (ig) => (ig.std_days ? `${ig.std_days} ngày` : '—'),
    },
    {
      key: 'std_days_unavail',
      header: 'Ngày QĐ (không sẵn)',
      width: 170,
      cell: (ig) => (ig.std_days_unavail ? `${ig.std_days_unavail} ngày` : '—'),
    },
    {
      key: 'apply_date',
      header: 'Ngày áp dụng',
      width: 120,
      cell: (ig) => formatApplyDate(ig.apply_date) || '—',
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 115,
      cell: (ig) => <ActiveStateBadge active={ig.is_active} />,
    },
    {
      // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (ig) => formatDateTime(ig.updated_at) || '',
    },
  ],
  filterConfig: {
    fields: [
      { name: 'code', label: 'Mã', type: 'text' },
      { name: 'name', label: 'Phân loại', type: 'text' },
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
      label: 'Mã phân loại',
      type: 'text',
      //  bao-CR-810: backend không cho đổi mã sau khi tạo (`ItemGroupUpdate` không có `code`) — khóa ô lúc sửa cho khớp.
      readonlyOnEdit: true,
      hiddenOnEdit: true,
      placeholder: 'VD: NTL, BB, NHAN…',
      pattern: PLAIN_CODE_RULE,
      hint: 'Chữ không dấu và số, viết liền. Để trống thì hệ thống tự sinh. Không sửa được sau khi tạo.',
    },
    {
      name: 'name',
      label: 'Tên phân loại',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      hiddenOnEdit: true,
      placeholder: 'VD: Nhãn, Chai, Thùng, Can, Túi…',
      hint: 'Không sửa được sau khi tạo, vì sản phẩm đang gắn theo tên này.',
    },
    {
      name: 'std_days',
      label: 'Số ngày quy định khi có sẵn hàng',
      type: 'text',
      placeholder: 'VD: 15',
      hint: 'Từ lúc đặt tới lúc nhận; dùng tính hạn giao và báo đơn gấp.',
    },
    {
      name: 'std_days_unavail',
      label: 'Số ngày quy định khi không sẵn',
      type: 'text',
      placeholder: 'VD: 30',
      hint: 'Khi nhà cung cấp phải sản xuất hoặc nhập khẩu thêm.',
    },
    {
      name: 'apply_date',
      label: 'Ngày áp dụng',
      type: 'custom',
      fitColumn: true,
      defaultValue: '',
      render: (ctx) => <ApplyDateField {...ctx} />,
    },
    {
      name: 'note',
      label: 'Ghi chú',
      type: 'textarea',
      fullWidth: true,
      placeholder: 'Ghi chú thêm về phân loại này…',
    },
    {
      name: 'is_active',
      label: 'Trạng thái hoạt động',
      type: 'custom',
      defaultValue: true,
      render: (ctx) => <ActiveSwitchField {...ctx} hint="Tắt thì ẩn khỏi ô chọn phân loại, dữ liệu cũ giữ nguyên." />,
    },
  ],
}
