import type {
  SiteMatrixResult,
  SiteMatrixRow,
  SubStockRow,
  SubWarehouse,
  WarehouseSite,
  WarehouseTree,
} from '../types/warehouse-site'

/**
 * Dữ liệu giả cho bài kiểm ba màn danh mục kho (bao-CR-810 phần B), theo bản phác 9: kho Dego Cần Thơ có bảy kho con, Kho cảng
 * có hai kho con theo luật kho thường, Kho tổng ghim đầu. Chỉ bài kiểm dùng tệp này.
 */

export function makeSub(patch: Partial<SubWarehouse> & Pick<SubWarehouse, 'id' | 'code' | 'name' | 'sub_kind'>): SubWarehouse {
  const counted = patch.sub_kind !== 4 && patch.sub_kind !== 5
  return {
    sort_order: patch.id,
    is_active: true,
    counted,
    misa_code: '',
    alias: '',
    item_group_ids: [],
    item_group_names: [],
    uses_stock_ledger: true,
    has_stock: false,
    has_docs: false,
    ...patch,
  }
}

export function makeSite({
  subs = [],
  ...patch
}: Partial<WarehouseSite> & Pick<WarehouseSite, 'id' | 'code' | 'name'>): WarehouseSite {
  return {
    warehouse_type: 1,
    warehouse_type_label: 'Nhà máy',
    kind: 'site',
    is_system: false,
    is_active: true,
    company_id: 4,
    company_name: 'Dego Organic',
    supplier_id: null,
    supplier_name: '',
    misa_code: '',
    alias: '',
    address: '',
    ward: '',
    province: '',
    contact_name: '',
    contact_phone: '',
    contact_email: '',
    receiving_hours: '',
    note: '',
    item_count: 0,
    short_count: 0,
    value: null,
    ...patch,
    //  Thứ tự cột đúng vị trí trong danh sách (1, 2, 3...), như máy chủ trả sau khi lưu.
    subs: subs.map((sub, index) => ({ ...sub, sort_order: index + 1 })),
  }
}

export const DEGO_CT = makeSite({
  id: 10,
  code: 'DEGOCT',
  name: 'Dego Cần Thơ',
  province: 'Cần Thơ',
  address: '12 Trần Hưng Đạo',
  misa_code: 'KCT',
  alias: 'CT,DEGO-CT',
  item_count: 128,
  short_count: 3,
  subs: [
    makeSub({ id: 11, code: 'NLDEGO', name: 'Nguyên liệu', sub_kind: 1, has_docs: true, has_stock: true, item_count: 40 }),
    makeSub({
      id: 12,
      code: 'VTBBDEGO',
      name: 'Bao bì',
      sub_kind: 1,
      has_docs: true,
      has_stock: true,
      item_count: 1250,
      item_group_ids: [7],
      item_group_names: ['Vật tư bao bì'],
    }),
    //  Không có `item_count`: như máy chủ cũ, ô Hàng quay về Có hàng / Trống.
    makeSub({ id: 13, code: 'TPDEGO', name: 'Thành phẩm', sub_kind: 1, has_stock: true }),
    makeSub({ id: 14, code: 'DEGOCTQ', name: 'Chờ kiểm', sub_kind: 2, has_docs: true, has_stock: true, item_count: 1 }),
    makeSub({ id: 15, code: 'DEGOCTL', name: 'Lỗi', sub_kind: 3, has_stock: true, item_count: 2 }),
    makeSub({ id: 16, code: 'DEGOCTH', name: 'Hủy', sub_kind: 5, uses_stock_ledger: false, item_count: 0 }),
  ],
})

/**
 * Kho đã rút gọn kho con (bao-CR-810, bản phác 16/12): một ngăn Dùng được chung cho mọi Loại mã, cộng ngăn riêng Lỗi, Chờ hủy.
 */
export const SLIM_CT = makeSite({
  id: 40,
  code: 'DEGOCT2',
  name: 'Dego Cần Thơ',
  item_count: 412,
  short_count: 1,
  subs: [
    makeSub({ id: 41, code: 'DEGOCT2D', name: 'Dùng được', sub_kind: 1, has_docs: true, has_stock: true, item_count: 412 }),
    makeSub({ id: 42, code: 'DEGOCT2L', name: 'Lỗi', sub_kind: 3, has_docs: true, has_stock: true, item_count: 6 }),
    makeSub({ id: 43, code: 'DEGOCT2H', name: 'Chờ hủy', sub_kind: 5, item_count: 0 }),
  ],
})

export const AGRI = makeSite({
  id: 20,
  code: 'AGRI',
  name: 'Agrifuture',
  warehouse_type: 2,
  warehouse_type_label: 'Nơi gia công',
  company_id: 5,
  company_name: 'Dego Lab',
  province: 'Long An',
  item_count: 40,
  short_count: 0,
  subs: [makeSub({ id: 21, code: 'AGRIDEGO', name: 'Hàng DEGO', sub_kind: 1 })],
})

export const OLD_SITE = makeSite({ id: 30, code: 'CU', name: 'Kho cũ', is_active: false, subs: [] })

export const TRANSIT = makeSite({
  id: 90,
  code: 'VANCHUYEN',
  name: 'Đang vận chuyển',
  warehouse_type: 4,
  warehouse_type_label: 'Đang vận chuyển',
  kind: 'transit',
  is_system: true,
  company_id: null,
  company_name: '',
  subs: [makeSub({ id: 91, code: 'VANCHUYEN1', name: 'Hàng đang đi đường', sub_kind: 0 })],
})

export const PORT = makeSite({
  id: 95,
  code: 'KHOCANG',
  name: 'Kho cảng',
  warehouse_type: 5,
  warehouse_type_label: 'Kho cảng',
  kind: 'port',
  is_system: true,
  company_id: null,
  company_name: '',
  subs: [
    makeSub({ id: 96, code: 'KHOCANG1', name: 'Hàng về cảng', sub_kind: 1 }),
    makeSub({ id: 97, code: 'KHOCANGQ', name: 'Chờ thông quan', sub_kind: 2 }),
  ],
})

export const TREE: WarehouseTree = {
  total: makeSite({ id: 1, code: 'KHOTONG', name: 'Kho tổng', kind: 'total', is_system: true, item_count: 200, short_count: 5 }),
  sites: [AGRI, OLD_SITE, DEGO_CT],
  system_sites: [TRANSIT, PORT],
}

/** Hai dòng đối chiếu bản phác 9: NAP0144 ở Bao bì (thiếu 150), TP1103 ở Thành phẩm (đủ). */
export const MATRIX_ROWS: SiteMatrixRow[] = [
  {
    product_id: 501,
    product_code: 'NAP0144',
    product_name: 'Nắp chai 144',
    brand_id: null,
    brand_name: '',
    unit_name: 'Cái',
    group_name: '',
    by_sub: { '12': 350, '14': 100, '15': 20, '16': 5 },
    on_hand_qty: 470,
    usable_qty: 350,
    pending_qc_qty: 100,
    defect_qty: 20,
    scrap_qty: 5,
    held_qty: 0,
    arriving_qty: 500,
    incoming_qty: 2000,
    min_qty: 1000,
    //  Cố ý KHÁC công thức tính tay (1000 − (350 + 500) = 150): giao diện phải bày đúng số máy chủ trả, không tự tính lại.
    short_qty: 180,
    avg_cost: 1200,
    value: 564000,
    scrap_value: 6000,
  },
  {
    product_id: 502,
    product_code: 'TP1103',
    product_name: 'Trà gừng 1103',
    brand_id: 3,
    brand_name: 'Dego',
    unit_name: 'Hộp',
    group_name: '',
    by_sub: { '13': 800 },
    on_hand_qty: 800,
    usable_qty: 800,
    pending_qc_qty: 0,
    defect_qty: 0,
    scrap_qty: 0,
    held_qty: 0,
    arriving_qty: 0,
    incoming_qty: 0,
    min_qty: 300,
    short_qty: 0,
    avg_cost: 25000,
    value: 20000000,
    scrap_value: 0,
  },
]

export const PENDING_ROW: SubStockRow = {
  product_id: 501,
  product_code: 'NAP0144',
  product_name: 'Nắp chai 144',
  brand_id: null,
  brand_name: '',
  unit_name: 'Cái',
  group_name: '',
  condition: 4,
  company_id: 1,
  lot_id: 31,
  lot_code: 'L2611',
  owner_type: 1,
  owner_id: 0,
  qty: 100,
  avg_cost: 1200,
  value: 120000,
  last_in_date: '2026-12-10',
  last_out_date: null,
  last_in_doc_id: 224,
  last_in_doc_code: 'PNK00224',
  last_in_reason: 'Nhập mua chờ kiểm',
}

/** Dòng ở kho con Lỗi: lần vào gần nhất chưa có phiếu (máy chủ trả rỗng) để kiểm ô để trống. */
export const DEFECT_ROW: SubStockRow = {
  ...PENDING_ROW,
  product_id: 502,
  product_code: 'TP1103',
  product_name: 'Trà gừng 1103',
  brand_id: 3,
  brand_name: 'Dego',
  lot_code: '',
  qty: 20,
  last_in_date: null,
  last_in_doc_id: null,
  last_in_doc_code: '',
  last_in_reason: '',
}

export function makeMatrixResult<Row>(items: Row[], canSeeValue = true): SiteMatrixResult<Row> {
  return {
    site: DEGO_CT,
    subs: [],
    items,
    total: items.length,
    kpi: {
      items_in_stock: 128,
      value: canSeeValue ? 1_860_000_000 : null,
      defect_items: 4,
      pending_qc_items: 2,
      short_items: 3,
      arriving_docs: 1,
    },
    can_see_value: canSeeValue,
  }
}
