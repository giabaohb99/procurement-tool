import { appRoutes } from '@/shared/constants/app-routes'
import {
  CONTRACT_EXPIRY,
  CONTRACT_PARTY_TYPE,
  CONTRACT_STATUS,
  type StatusOption,
} from '@/shared/constants/statuses'
import { queryKeys } from '@/shared/constants/query-keys'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { CONTRACT_FILTER_FIELDS } from './contract-filter-fields'
import { contractTypeLabel } from './contract-type-options'
import { ActiveSwitchField } from '../components/active-switch-field'
import { ContractDetailHero } from '../components/contract-detail-hero'
import { ContractDetailRelated } from '../components/contract-detail-related'
import { ContractStatusBadge } from '../components/contract-status-badge'
import { ContractExpiryCell, DaysLeftCell, ProcessingChip } from '../components/expiry-cells'
import { ProcessingContractField } from '../components/processing-contract-field'
import { ProcessorImportButton } from '../components/processor-import-button'
import { SupplierContractCard } from '../components/supplier-contract-card'
import type { Contract } from '../types/contract'

/**
 * Ô lọc *Hạn* (bao-CR-818, N1): lọc theo ĐÚNG nhãn đang hiện ở cột Hiệu lực — dòng gia công theo ngưỡng gia công, dòng
 * thường theo mốc 30. *Đang gia hạn* gom vào đây thay vì một ô riêng.
 */
export const EXPIRY_FILTER_OPTIONS = [
  //  Ba nhãn của bộ mã `CONTRACT_EXPIRY` (sinh tự động), cộng hai lựa chọn lọc riêng máy chủ nhận ở tham số `expiry`.
  ...CONTRACT_EXPIRY.map(({ value, label }) => ({ value, label })),
  { value: 'renewing', label: 'Đang gia hạn' },
  { value: 'no_end', label: 'Không có ngày hết hạn' },
]

// Ô chọn dựng từ bộ mã sinh tự động (`@/shared/constants/statuses`) — không khai lại tay.
const toOptions = (set: readonly StatusOption[]) =>
  set.map(({ value, label }) => ({ value, label }))

const PARTY_TYPE_OPTIONS = toOptions(CONTRACT_PARTY_TYPE)
const STATUS_OPTIONS = toOptions(CONTRACT_STATUS)

/** Nhóm ô của biểu mẫu, dùng chung cho trang thêm và trang chi tiết. */
const SECTION = { INFO: 'Thông tin hợp đồng', PARTIES: 'Các bên ký kết', TERM: 'Thời hạn và ký kết' }

export const CONTRACT_CRUD_CONFIG: CrudConfig<Contract> = {
  entity: 'contract',
  title: 'Hợp đồng',
  unitLabel: 'hợp đồng',
  apiPath: '/api/contracts',
  storageKey: 'production.contracts',
  createRoute: appRoutes.production.contractNew,
  listRoute: appRoutes.production.contracts,
  //  Tab *Hợp đồng* của nhà cung cấp đọc khóa truy vấn riêng: tạo / sửa / xóa xong phải làm mới cả chỗ đó (duoc-CR-884).
  alsoInvalidate: [queryKeys.production.allContracts],
  detailRoute: (id) => appRoutes.production.contractDetail(id),
  //  `q` dò cả số hợp đồng, tên hợp đồng, tên và mã đối tác (duoc-CR-870); `title` cũ chỉ dò tên.
  searchParam: 'q',
  searchPlaceholder: 'Tìm số, tên hợp đồng, đối tác…',
  quickFilters: [
    {
      key: 'party_type',
      label: 'Bên ký kết',
      type: 'select',
      options: PARTY_TYPE_OPTIONS,
    },
    {
      key: 'status',
      label: 'Trạng thái',
      type: 'select',
      options: STATUS_OPTIONS,
    },
    //  `allLabel`: câu ghép *Tất cả tình trạng hạn* dài quá ô, bị cắt cụt (duoc-CR-870).
    { key: 'expiry', label: 'Tình trạng hạn', type: 'select', allLabel: 'Mọi thời hạn', mobilePinned: true, options: EXPIRY_FILTER_OPTIONS },
    {
      key: 'company_id',
      label: 'Công ty ký',
      type: 'select',
      sourceUrl: '/api/companies',
      permission: { entity: 'company', action: 'read' },
    },
    {
      key: 'is_processing',
      label: 'Hợp đồng gia công',
      allLabel: 'Mọi hợp đồng',
      type: 'select',
      options: [
        { value: 'true', label: 'Hợp đồng gia công' },
        { value: 'false', label: 'Không phải gia công' },
      ],
    },
  ],
  filterConfig: {
    fields: CONTRACT_FILTER_FIELDS,
  },
  getItemName: (c) => `${c.title} (${c.code})`,
  deleteWarning:
    'Xóa hợp đồng sẽ giải phóng các tệp đính kèm văn bản hợp đồng này. Bạn có chắc chắn muốn xóa không?',
  //  Khổ điện thoại (duoc-CR-870): thẻ hợp đồng và thanh công cụ gọn, ô Tình trạng hạn bày sẵn.
  mobileCard: (c) => <SupplierContractCard contract={c} partyName={c.party_name || c.party_code} />,
  mobileSort: true,
  mobileToolbar: true,
  mobileStickyFooter: true,
  renderMobileToolbarExtra: () => <ProcessorImportButton kind="contract" compact />,
  //  Trang chi tiết (duoc-CR-870): chạy hết bề ngang, trái là ô nhập, phải là thời hạn kèm nút gia công, đối tác, tệp, lịch sử (không chia tab).
  detailMaxWidth: 'max-w-none',
  extraBeside: true,
  extraTabLabel: 'Thời hạn, đối tác, tệp',
  hideIdentityCard: true,
  hideActivity: true,
  divideFormSections: true,
  renderFormHeader: (c) => <ContractDetailHero contract={c} />,
  renderExtra: (c, { formDirty }) => <ContractDetailRelated contract={c} formDirty={formDirty} />,
  //  bao-CR-818: nút Lưu theo `can_edit` của máy chủ (phạm vi ghi), không chỉ theo quyền `contract.write` (S10).
  canEditItem: (c) => c.can_edit !== false,
  //  Bỏ cờ gia công thì bỏ luôn *đang gia hạn* đã nạp sẵn, kẻo máy chủ trả 422 (rà cụm 1, G10).
  buildPayload: (payload) =>
    payload.is_processing === false ? { ...payload, is_renewing: false, renewal_note: '' } : payload,
  //  bao-CR-818: nhập Excel hợp đồng gia công (đối tượng 7); nút tự ẩn khi thiếu quyền.
  renderToolbarExtra: () => <ProcessorImportButton kind="contract" />,
  columns: [
    {
      key: 'code',
      header: 'Số hợp đồng',
      width: 130,
      sortable: true,
      hideable: false,
      defaultPinned: true,
      cell: (c) => (
        <span className="inline-flex flex-wrap items-center gap-1.5">
          <span className="font-semibold text-navy dark:text-foreground">{c.code}</span>
          {c.is_processing && <ProcessingChip />}
        </span>
      ),
    },
    {
      key: 'title',
      header: 'Tên / Trích yếu hợp đồng',
      width: 225,
      sortable: true,
      wrap: true,
      hideable: false,
      cell: (c) => c.title || '(Không có tiêu đề)',
    },
    {
      key: 'party_type',
      header: 'Bên ký kết',
      sortable: true,
      width: 185,
      wrap: true,
      cell: (c) => (
        <div>
          <div className="font-medium text-foreground">{c.party_name || '—'}</div>
          <div className="text-xs text-muted-foreground">
            {c.party_type_label || c.party_type} {c.party_code ? `(${c.party_code})` : ''}
          </div>
        </div>
      ),
    },
    {
      key: 'expiry',
      header: 'Hiệu lực',
      sortable: true,
      width: 175,
      cell: (c) => <ContractExpiryCell contract={c} />,
    },
    {
      //  bao-CR-818: đếm ngược tới ngày hết hạn; xếp theo chính ngày hết hạn.
      key: 'days_left',
      header: 'Còn lại',
      width: 130,
      sortable: true,
      sortKey: 'end_date',
      cell: (c) => <DaysLeftCell days={c.days_left} state={c.is_processing ? (c.processor_expiry ?? null) : undefined} />,
    },
    {
      key: 'end_date',
      header: 'Ngày hết hạn',
      width: 120,
      sortable: true,
      cell: (c) => formatDate(c.end_date) || 'Không thời hạn',
    },
    {
      key: 'status',
      header: 'Trạng thái',
      width: 120,
      sortable: true,
      cell: (c) => <ContractStatusBadge contract={c} />,
    },
    {
      key: 'contract_type',
      header: 'Loại hợp đồng',
      sortable: true,
      width: 140,
      cell: (c) => contractTypeLabel(c.contract_type) || '—',
    },
    {
      key: 'start_date',
      header: 'Ngày ký',
      width: 110,
      sortable: true,
      cell: (c) => formatDate(c.start_date) || '—',
    },
    {
      key: 'signed',
      header: 'Trạng thái ký',
      sortable: true,
      width: 110,
      cell: (c) => (c.signed ? <span className="text-muted-foreground">Đã ký</span> : <Badge variant="secondary">Chưa ký</Badge>),
    },
    {
      key: 'note',
      header: 'Ghi chú',
      width: 200,
      wrap: true,
      defaultHidden: true,
      cell: (c) => c.note || '—',
    },
    {
      // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (c) => formatDateTime(c.updated_at) || '',
    },
  ],
  formFields: [
    {
      name: 'title',
      section: SECTION.INFO,
      label: 'Tên / Trích yếu hợp đồng',
      type: 'text',
      required: true,
      fullWidth: true,
      placeholder: 'VD: Hợp đồng nguyên tắc cung ứng bao bì carton 2026',
    },
    {
      name: 'code',
      section: SECTION.INFO,
      label: 'Số / Mã hợp đồng',
      type: 'text',
      // `ContractUpdate` ở backend KHÔNG có trường `code`: gửi lên thì bị bỏ im
      // lặng, người dùng sửa xong thấy "Đã lưu" mà số hợp đồng vẫn y nguyên.
      readonlyOnEdit: true,
      hiddenOnEdit: true,
      placeholder: 'VD: HD00001 (để trống tự sinh mã)',
      hint: 'Mã độc nhất nhận diện hợp đồng; đặt xong không đổi được.',
    },
    {
      name: 'contract_type',
      section: SECTION.INFO,
      label: 'Loại hợp đồng',
      type: 'select',
      // Nạp từ backend chứ không khai tĩnh (CR-118): backend chặn mã lạ bằng 422, nên
      // danh sách chọn phải là ĐÚNG bộ backend đang nhận, không phải bản chép tay dễ lệch.
      source: { url: '/api/contracts/meta/types', valueKey: 'value', labelKey: 'label' },
      defaultValue: 'purchase',
    },
    {
      name: 'status',
      section: SECTION.INFO,
      label: 'Trạng thái hợp đồng',
      type: 'select',
      options: STATUS_OPTIONS,
      defaultValue: 'active',
    },
    {
      name: 'company_id',
      section: SECTION.PARTIES,
      label: 'Công ty ký hợp đồng',
      type: 'select',
      source: { url: '/api/companies', valueKey: 'id', labelKey: 'name' },
      // Khai theo DẠNG LƯU: `company_id` là số, 0 = chưa gắn pháp nhân. Để trống
      // thì form gửi chuỗi rỗng và `ContractCreate.company_id: int` trả 422.
      defaultValue: 0,
      placeholder: 'Chọn pháp nhân đứng tên',
    },
    {
      name: 'party_type',
      section: SECTION.PARTIES,
      label: 'Loại đối tác ký kết',
      type: 'select',
      options: PARTY_TYPE_OPTIONS,
      defaultValue: 'supplier',
    },
    {
      name: 'party_code',
      section: SECTION.PARTIES,
      label: 'Mã đối tác',
      type: 'text',
      placeholder: 'VD: NCC00001',
      hint: 'Điền mã nhà cung cấp hoặc đối tác liên quan.',
    },
    {
      name: 'party_name',
      section: SECTION.PARTIES,
      label: 'Tên đối tác',
      type: 'text',
      placeholder: 'VD: Công ty TNHH Bao Bì Dego',
      hint: 'Tự động điền theo mã NCC nếu có.',
    },
    {
      name: 'start_date',
      mobileHalf: true,
      section: SECTION.TERM,
      label: 'Ngày ký / Bắt đầu',
      type: 'date',
    },
    {
      name: 'end_date',
      mobileHalf: true,
      section: SECTION.TERM,
      label: 'Ngày hết hạn',
      type: 'date',
    },
    {
      name: 'signed',
      section: SECTION.TERM,
      label: 'Đã hoàn tất ký kết',
      type: 'custom',
      fitColumn: true,
      defaultValue: true,
      render: (ctx) => <ActiveSwitchField {...ctx} plain label="Đã hoàn tất ký kết" hint="Tắt thì hợp đồng mang nhãn Chưa ký." />,
    },
    {
      //  bao-CR-818: `null` = chưa chạm, máy chủ tự đặt theo cờ nơi gia công của bên ký (xem `ProcessingContractField`).
      name: 'is_processing',
      section: SECTION.TERM,
      label: 'Hợp đồng gia công',
      type: 'custom',
      fitColumn: true,
      defaultValue: null,
      render: ({ control, name, disabled }) => (
        <ProcessingContractField control={control} name={name} disabled={disabled} />
      ),
    },
    {
      name: 'is_renewing',
      section: SECTION.TERM,
      label: 'Đang gia hạn',
      type: 'custom',
      fitColumn: true,
      defaultValue: false,
      render: (ctx) => <ActiveSwitchField {...ctx} plain label="Đang gia hạn" hint="Đã quá hạn mà đang làm thủ tục gia hạn." />,
      //  Chỉ hợp đồng gia công (máy chủ trả 422 cho hợp đồng thường, rà cụm 2 C2). Hợp đồng mới chưa chạm ô gia công (`null`) cũng ẩn:
      //  muốn đánh dấu thì dùng nút riêng ở chi tiết sau khi lưu.
      showWhen: (v) => Boolean(v.end_date) && v.is_processing === true,
    },
    {
      name: 'renewal_note',
      section: SECTION.TERM,
      label: 'Ghi chú gia hạn',
      type: 'textarea',
      fitColumn: true,
      defaultValue: '',
      placeholder: 'VD: đã gửi bản gia hạn cho nơi gia công ký',
      showWhen: (v) => Boolean(v.end_date) && v.is_processing === true && v.is_renewing === true,
    },
    {
      name: 'note',
      label: 'Ghi chú và điều khoản phụ',
      type: 'textarea',
      placeholder: 'Nhập ghi chú thêm về hợp đồng...',
      fullWidth: true,
    },
  ],
}
