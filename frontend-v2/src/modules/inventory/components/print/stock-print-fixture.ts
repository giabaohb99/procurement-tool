import type { StockDocPrint, StockPrintCell, StockPrintLine, StockPrintSheet } from './stock-print-types'

/**
 * Dữ liệu in giả, đúng kiểu `StockDocPrintOut` (bước 0 `c06a266b8`), lấy theo bản phác `mockup-mau-in-phieu-kho.html`. Dùng
 * cho bài kiểm tới khi đường `GET /api/stock/docs/{id}/print` có dữ liệu thật (đang trả 501). Tên người, mã số thuế là bịa.
 */

export function makeLine(overrides: Partial<StockPrintLine> = {}): StockPrintLine {
  return {
    no: 1,
    product_code: 'CHT0151',
    product_name: 'Vỏ chai 500 ml',
    unit_name: 'Cái',
    brand_label: '',
    condition_label: '',
    to_condition_label: '',
    qty_requested: '1000',
    qty: '1000',
    usable_qty: null,
    defect_qty: null,
    diff_qty: null,
    shortage_action_label: '',
    target_sub_name: '',
    pack_qty: '10',
    lot_no: '',
    mfg_date: null,
    unit_cost: '2000',
    amount: '2000000',
    sale_price: null,
    sale_amount: null,
    request_date: null,
    note: '',
    ...overrides,
  }
}

export function makeCell(key: string, role: string, overrides: Partial<StockPrintCell> = {}): StockPrintCell {
  return { key, role, name: '', signature: '', signed_at: null, ...overrides }
}

/** Năm ô ký của bộ hai tờ (mục 13.6): người lập có tên, ảnh nhưng không giờ; thủ kho xuất đã xác nhận. */
export const PAIR_CELLS: StockPrintCell[] = [
  makeCell('creator', 'Người lập', { name: 'Phạm Thu Hà', signature: '/sig/ha.png' }),
  makeCell('keeper_out', 'Thủ kho xuất', {
    name: 'Nguyễn Văn An',
    signature: '/sig/an.png',
    signed_at: '2026-12-15T08:40:00+07:00',
  }),
  makeCell('keeper_in', 'Thủ kho nhập', {
    name: 'Trần Minh Bảo',
    signature: '/sig/bao.png',
    signed_at: '2026-12-16T10:05:00+07:00',
  }),
  makeCell('accountant', 'Kế toán', { name: 'Lâm Thị Kim', signature: '/sig/kim.png', signed_at: '2026-12-17T09:12:00+07:00' }),
  makeCell('head', 'Trưởng bộ phận'),
]

export function makeSheet(overrides: Partial<StockPrintSheet> = {}): StockPrintSheet {
  return {
    key: 'main',
    title: 'PHIẾU KHO',
    subtitle: '',
    number_line: '',
    related_line: '',
    date_line: '',
    to_label: '',
    footer_line: '',
    receive_note: '',
    columns: ['no', 'product_code', 'product_name', 'unit_name', 'qty', 'unit_cost', 'amount', 'note'],
    lines: [makeLine()],
    total_qty: '1000',
    total_amount: '2000000',
    signature_cells: [makeCell('creator', 'Người lập'), makeCell('poster', 'Người xác nhận'), makeCell('acc', 'Kế toán')],
    ...overrides,
  }
}

export function makePrint(overrides: Partial<StockDocPrint> = {}): StockDocPrint {
  return {
    template: 8,
    templates: [8],
    company: { name: 'CÔNG TY TNHH DEGO MẪU', address: 'Khu công nghiệp A, Cần Thơ', tax_code: '1800000000' },
    doc: {
      code: 'PC20140',
      doc_no: '',
      is_draft: false,
      copy_kind: null,
      doc_date: '2026-12-15',
      doc_type: 3,
      transfer_kind: 0,
      reason_name: 'Chuyển kho',
      source_code: '',
      invoice_no: '',
      note: 'Chuẩn bị bao bì cho đơn IDA làm tại AGRI',
      cost_note: '',
      driver_name: 'Lê Văn Sáu',
      vehicle_no: '65C-678.90',
      receiver_name: '',
      deliverer_name: '',
      delivery_address: '',
      counter_company_name: '',
      print_note: '',
      reverses_doc_no: '',
      send_doc_id: null,
      send_doc_no: '',
    },
    requester: { name: 'Phạm Thu Hà', department: 'Điều phối sản xuất', position: 'Nhân viên', manager_name: 'Hồ Văn Phúc' },
    from_label: 'DEGOCT › Bao bì',
    to_label: 'AGRI',
    show_value: true,
    value_toggle: { allowed: true, default_on: true },
    has_brand_change: false,
    sheets: [makeSheet()],
    ...overrides,
  }
}

/** Mẫu 6 in từ phiếu gửi, bản lưu: hai tờ, đổi thương hiệu DEGO → IDA, mặc định không in giá. */
export function makeTransitPair(overrides: Partial<StockDocPrint> = {}): StockDocPrint {
  const base = makePrint()
  return makePrint({
    template: 6,
    templates: [6, 3],
    doc: { ...base.doc, copy_kind: 1 },
    has_brand_change: true,
    value_toggle: { allowed: true, default_on: false },
    show_value: false,
    sheets: [
      makeSheet({
        key: 'issue',
        title: 'PHIẾU XUẤT KHO',
        subtitle: 'Chuyển kho giữa hai kho vật lý, chuyến PC20140',
        number_line: 'PC20140',
        columns: [
          'no', 'product_code', 'product_name', 'brand_label', 'unit_name', 'qty_requested', 'qty', 'pack_qty',
          'mfg_date', 'lot_no', 'unit_cost', 'amount', 'note',
        ],
        lines: [makeLine({ brand_label: 'DEGO → IDA', note: 'Dư 5% hao nhãn', unit_cost: null, amount: null })],
        total_amount: null,
        signature_cells: PAIR_CELLS,
      }),
      makeSheet({
        key: 'receipt',
        title: 'PHIẾU NHẬP KHO',
        subtitle: 'Chuyển kho giữa hai kho vật lý, chuyến PC20140',
        number_line: 'PC20140',
        related_line: 'nhận: PC20151, PC20152 · hao hụt: PX20153',
        receive_note: '20 vỏ chai vỡ khi dỡ hàng',
        date_line: 'Ngày nhận 16/12/2026',
        to_label: 'AGRI › Hàng DEGO; AGRI › Lỗi',
        columns: [
          'no', 'product_code', 'product_name', 'brand_label', 'unit_name', 'qty', 'usable_qty', 'defect_qty',
          'diff_qty', 'shortage_action_label', 'pack_qty', 'unit_cost', 'amount', 'note',
        ],
        lines: [
          makeLine({
            brand_label: 'DEGO → IDA',
            usable_qty: '980',
            defect_qty: '0',
            diff_qty: '-20',
            shortage_action_label: 'Hao hụt',
            note: '20 vỏ vỡ khi dỡ hàng',
            unit_cost: null,
            amount: null,
          }),
        ],
        total_amount: null,
        signature_cells: PAIR_CELLS,
      }),
    ],
    ...overrides,
  })
}
