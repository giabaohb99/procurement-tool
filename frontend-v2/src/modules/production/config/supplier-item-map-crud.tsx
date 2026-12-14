import { BadgeCheck, CircleDashed, Factory, Hash, Package, Undo2 } from 'lucide-react'

import { useAuthStore } from '@/core/auth/auth-store'

import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_KIND, SUPPLIER_ITEM_MAP_STATUS, SUPPLIER_ITEM_MAP_STATUS_CODE, labelOf } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { DecisionTimeline } from '@/shared/decision-timeline'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import { PackagingExcelImportButton } from '@/modules/procurement/components/packaging-excel-import-button'
import { itemMasterApi } from '../api/item-master-api'
import { ProductCodePickerField } from '../components/product-code-picker-field'
import { RecordSidePanel } from '../components/record-side-panel'
import { SupplierItemMapStatusCard } from '../components/supplier-item-map-status-card'
import type { SupplierItemMap } from '../types/supplier-item-map'
import { SUPPLIER_ITEM_MAP_IMPORT } from './supplier-item-map-import'

/**
 * Lọc dòng CHỐT ĐƯỢC trước khi gửi: máy chủ chốt cả lô hoặc không dòng nào, nên một dòng hỏng (đã chốt, ngưng dùng, mã DEGO
 * chưa có, hay do chính mình nhập) sẽ làm hỏng cả lô. Bỏ chúng ra ở đây và nói rõ bỏ mấy dòng.
 */
export function splitConfirmableMaps(rows: SupplierItemMap[], userId: number | undefined) {
  const ok: SupplierItemMap[] = []
  let mine = 0
  let blocked = 0
  for (const r of rows) {
    if (r.status !== SUPPLIER_ITEM_MAP_STATUS_CODE.DRAFT || r.product_exists === false) blocked += 1
    else if (userId && (r.created_by === userId || r.updated_by === userId)) mine += 1
    else ok.push(r)
  }
  return { ok, mine, blocked }
}

async function confirmSelectedMaps(rows: SupplierItemMap[]) {
  const { ok, mine, blocked } = splitConfirmableMaps(rows, useAuthStore.getState().user?.id)
  const notes = [
    mine ? `${mine} dòng do bạn nhập, cần người khác chốt` : '',
    blocked ? `${blocked} dòng đã chốt, ngưng dùng hoặc mã DEGO chưa có` : '',
  ].filter(Boolean)
  if (ok.length === 0) throw new Error(`Không có dòng nào chốt được: ${notes.join('; ')}.`)
  const res = await itemMasterApi.confirmMaps(ok.map((r) => r.id))
  return `Đã chốt ${res.changed} cặp mã` + (notes.length ? `. Bỏ qua ${notes.join('; ')}.` : '')
}

/** Gửi mọi dòng đã chọn: máy chủ tự bỏ qua dòng chưa chốt. Không lọc theo trạng thái ở đây vì bản ghi trong trình duyệt có
 *  thể cũ hơn máy chủ (vừa chốt xong, danh sách chưa nạp lại) — lọc theo nó thì bỏ chốt hụt. */
async function unconfirmSelectedMaps(rows: SupplierItemMap[]) {
  const res = await itemMasterApi.unconfirmMaps(rows.map((r) => r.id))
  if (res.changed === 0) throw new Error('Không có dòng nào đang ở trạng thái đã chốt.')
  return `Đã bỏ chốt ${res.changed} cặp mã`
}

const statusOptions = SUPPLIER_ITEM_MAP_STATUS.map((o) => ({ value: o.value, label: o.label }))
const kindOptions = ITEM_KIND.map((o) => ({ value: Number(o.value), label: o.label }))

/**
 * Bảng đối chiếu MÃ NCC GIA CÔNG → MÃ DEGO (QLSX đợt đầu, CN-SX-05; câu 11 chốt 30/11/2026: QLDL chốt, NCC không xác nhận).
 * Một mã NCC có thể là BỘ nhiều mã DEGO (Hà Long: chai + nắp) — mỗi thành phần một dòng có "số lượng trong bộ".
 * Sổ `/ui`: thêm mới là trang riêng (C-02), cột phải Trạng thái chốt + Trao đổi + Lịch sử (UX-02), ô chọn có ô tìm (UX-03).
 */
export const SUPPLIER_ITEM_MAP_CRUD_CONFIG: CrudConfig<SupplierItemMap> = {
  entity: 'supplier_item_map',
  title: 'Mã NCC gia công',
  description: 'Đối chiếu mã của nhà cung cấp gia công với mã DEGO. Chỉ dòng đã chốt dùng để tự đổi mã khi nạp tồn, công nợ NCC gửi.',
  unitLabel: 'mã NCC',
  apiPath: '/api/supplier-item-maps',
  storageKey: 'production.supplier-item-maps',
  detailMaxWidth: 'max-w-none',
  listRoute: appRoutes.production.supplierItemMaps,
  createRoute: appRoutes.production.supplierItemMapNew,
  detailRoute: (id) => appRoutes.production.supplierItemMapDetail(id),
  sidePanel: (r) => (
    <>
      <SupplierItemMapStatusCard row={r} />
      <DecisionTimeline apiPath="/api/supplier-item-maps" id={r.id} />
      <RecordSidePanel entity="supplier_item_map" entityId={r.id} />
    </>
  ),
  renderToolbarExtra: () => <PackagingExcelImportButton kind={SUPPLIER_ITEM_MAP_IMPORT} />,
  bulkActions: [
    { key: 'confirm', label: 'Chốt', icon: BadgeCheck, action: 'approve', run: confirmSelectedMaps },
    { key: 'unconfirm', label: 'Bỏ chốt', icon: Undo2, action: 'approve', variant: 'outline', run: unconfirmSelectedMaps },
  ],
  searchParam: 'supplier_item_code',
  searchPlaceholder: 'Tìm theo mã NCC…',
  quickFilters: [
    { key: 'status', label: 'Trạng thái', type: 'select', options: statusOptions },
  ],
  getItemName: (r) => `${r.supplier_item_code} → ${r.product_code}`,
  deleteWarning: 'Xóa dòng đối chiếu thì lần nạp tồn / công nợ sau của NCC này sẽ không đổi được mã đó.',
  chips: (r) => [
    { icon: Factory, text: r.supplier_name || r.supplier_code },
    { icon: Hash, text: `Mã NCC ${r.supplier_item_code}`, tone: 'code' as const },
    { icon: Package, text: `Mã DEGO ${r.product_code}` },
    {
      icon: r.status === SUPPLIER_ITEM_MAP_STATUS_CODE.CONFIRMED ? BadgeCheck : CircleDashed,
      text: labelOf(SUPPLIER_ITEM_MAP_STATUS, String(r.status)),
      tone: r.status === SUPPLIER_ITEM_MAP_STATUS_CODE.CONFIRMED ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: [
    {
      key: 'supplier_code',
      header: 'Nhà cung cấp',
      width: 140,
      sortable: true,
      cell: (r) => <span title={r.supplier_name}>{r.supplier_code}</span>,
    },
    {
      key: 'supplier_item_code',
      header: 'Mã NCC',
      width: 140,
      sortable: true,
      hideable: false,
      cell: (r) => <span className="font-semibold text-primary">{r.supplier_item_code}</span>,
    },
    { key: 'supplier_item_name', header: 'Tên NCC đặt', width: 240, wrap: true, cell: (r) => r.supplier_item_name || '—' },
    {
      key: 'product_code',
      header: 'Mã DEGO',
      width: 130,
      sortable: true,
      hideable: false,
      cell: (r) => (
        <span className={r.product_exists === false ? 'font-medium text-destructive' : 'font-medium'}>{r.product_code}</span>
      ),
    },
    {
      key: 'product_name',
      header: 'Tên mã DEGO',
      width: 280,
      wrap: true,
      cell: (r) =>
        r.product_exists === false ? (
          <span className="text-destructive">Không có trong danh mục mã hàng</span>
        ) : (
          <span className="text-muted-foreground">{r.product_name}</span>
        ),
    },
    { key: 'qty_per_unit', header: 'SL trong bộ', width: 110, align: 'right', cell: (r) => Number(r.qty_per_unit) },
    {
      key: 'status',
      header: 'Trạng thái',
      width: 120,
      sortable: true,
      cell: (r) => (
        <Badge variant={r.status === SUPPLIER_ITEM_MAP_STATUS_CODE.CONFIRMED ? 'default' : 'secondary'}>
          {labelOf(SUPPLIER_ITEM_MAP_STATUS, String(r.status))}
        </Badge>
      ),
    },
    { key: 'confirmed_by_name', header: 'Người chốt', width: 160, cell: (r) => r.confirmed_by_name || '—' },
    {
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (r) => formatDateTime(r.updated_at) || '',
    },
  ],
  filterConfig: {
    fields: [
      { name: 'supplier_code', label: 'Nhà cung cấp (mã)', type: 'text' },
      { name: 'supplier_item_code', label: 'Mã NCC', type: 'text' },
      { name: 'supplier_item_name', label: 'Tên NCC đặt', type: 'text' },
      { name: 'product_code', label: 'Mã DEGO', type: 'text' },
      { name: 'status', label: 'Trạng thái', type: 'select', options: statusOptions },
    ],
  },
  formFields: [
    {
      name: 'supplier_code',
      label: 'Nhà cung cấp gia công',
      type: 'select',
      searchable: true,
      required: true,
      source: { url: '/api/suppliers', valueKey: 'code', labelKey: 'name' },
      placeholder: 'Chọn nhà cung cấp',
    },
    {
      name: 'supplier_item_code',
      label: 'Mã của NCC',
      type: 'text',
      required: true,
      placeholder: 'VD: CHIDA00119, TUIDA00159',
      hint: 'Một mã NCC là một BỘ nhiều mã DEGO (chai + nắp) thì khai mỗi thành phần một dòng, cùng mã NCC.',
    },
    { name: 'supplier_item_name', label: 'Tên NCC đặt', type: 'text', fullWidth: true },
    {
      name: 'product_code',
      label: 'Mã DEGO',
      type: 'custom',
      required: true,
      render: ({ control, name, disabled }) => (
        <ProductCodePickerField control={control} name={name} disabled={disabled} label="Mã DEGO" />
      ),
    },
    {
      name: 'qty_per_unit',
      label: 'Số lượng trong 1 đơn vị mã NCC',
      type: 'number',
      defaultValue: 1,
      hint: 'Bộ chai + nắp: mỗi thành phần 1. Đổi mã NCC, mã DEGO hay số lượng của dòng đã chốt thì phải chốt lại.',
    },
    { name: 'item_kind', label: 'Nhóm', type: 'select', options: kindOptions, defaultValue: 3 },
    { name: 'note', label: 'Ghi chú', type: 'textarea', fullWidth: true },
  ],
}
