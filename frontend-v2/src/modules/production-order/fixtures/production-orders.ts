import { MOCK_DEPTS } from '../mock/mock-catalog'
import type { MockApprovalBranch, MockDeptBlock, MockManualStatus, MockOrder, MockReceipt, MockReceiptKind } from '../mock/mock-types'

/**
 * 22 Đơn hàng sản xuất mẫu DHSX00031..52 (mã thật: DHSX + id 5 chữ số), chép từ bản mẫu màn hình 1.1 (hàm `seed`), phủ đủ 18 trạng thái.
 * Chủ tệp: Agent 2. Mã dòng đơn = số đơn x 100 + thứ tự dòng (DHSX00031 dòng 1 là 3101); mã dòng yêu cầu
 * theo cùng luật ở `production-requests.ts` (YCSX00012 dòng 1 là 1201).
 */
type DeptOverride = Record<string, { state: string; fields?: Record<string, string> }>
type RawLine = [requestLineId: number | null, productId: number, qty: number, sample?: number, depts?: DeptOverride]

const STAFF = 'Chuyên viên Sản xuất 1'
const MANAGER = 'Quản lý sản xuất'
const APPROVER: Record<string, string> = {
  pl: 'Người duyệt Pháp lý',
  nl: 'Người duyệt Nguyên liệu, BTP',
  vt: 'Người duyệt Vật tư bao bì',
  gv: 'Người duyệt Giá vốn',
  sc: 'Người duyệt Sự cố',
  dl: 'Người duyệt QLDL',
  ql: 'Người duyệt Quản lý sản xuất',
}

const KIND: Record<string, MockReceiptKind> = { NTP: 1, MAU: 2, DU: 3, CK: 4, TRA: 5 }
const MANUAL: Record<string, number> = {
  chonl: 50, dodang: 60, sankho: 70, chokq: 90, chopa: 100, chohd: 110, dudk: 120,
  kiemnhan: 130, chokybb: 140, tple: 150, tamngung: 160, huy: 180,
}

function deptBlocks(override?: DeptOverride): Record<string, MockDeptBlock> {
  const blocks: Record<string, MockDeptBlock> = {}
  for (const dept of MOCK_DEPTS) {
    const custom = override?.[dept.key]
    blocks[dept.key] = { state: custom?.state ?? (dept.key === 'nl' ? 'Đủ tồn' : 'Duyệt'), fields: custom?.fields ?? {} }
  }
  return blocks
}

type Approval = { approval_state: number; branches: MockApprovalBranch[] }

function approvedAll(date: string): Approval {
  return { approval_state: 3, branches: MOCK_DEPTS.map((d) => ({ dept: d.key, state: 3, by_name: APPROVER[d.key], at: date, note: '' })) }
}

function draft(): Approval {
  return { approval_state: 1, branches: MOCK_DEPTS.map((d) => ({ dept: d.key, state: 1, by_name: '', at: null, note: '' })) }
}

function inReview(done: string[], date: string): Approval {
  const legalDone = done.includes('pl')
  return {
    approval_state: 2,
    branches: MOCK_DEPTS.map((d) =>
      done.includes(d.key)
        ? { dept: d.key, state: 3, by_name: APPROVER[d.key], at: date, note: '' }
        : { dept: d.key, state: d.key === 'pl' || legalDone ? 2 : 1, by_name: '', at: null, note: '' },
    ),
  }
}

interface OrderExtra {
  approval?: Approval
  dates?: [sent?: string, material?: string, expected?: string]
  manual?: [key: string, reason: string, at: string, byManager?: boolean]
  closed?: boolean
  note?: string
  receipts?: MockReceipt[]
  log?: { at: string; by_name: string; text: string }[]
}

function order(no: number, date: string, processorId: number, companyId: number, lines: RawLine[], extra: OrderExtra = {}): MockOrder {
  const id = no
  const approval = extra.approval ?? approvedAll(date)
  const [sent, material, expected] = extra.dates ?? []
  const manual: MockManualStatus | null = extra.manual
    ? { status: MANUAL[extra.manual[0]], reason: extra.manual[1], at: extra.manual[2], by_name: extra.manual[3] ? MANAGER : STAFF }
    : null
  return {
    id,
    code: `DHSX000${no}`,
    order_date: date,
    company_id: companyId,
    processor_id: processorId,
    owner_id: 2,
    note: extra.note ?? '',
    ...approval,
    sent_date: sent ?? null,
    material_date: material ?? null,
    expected_date: expected ?? null,
    manual,
    closed: extra.closed ?? false,
    close_reason: '',
    split_from_id: null,
    lines: lines.map(([requestLineId, productId, qty, sample, depts], index) => ({
      id: id * 100 + index + 1,
      line_no: index + 1,
      request_line_id: requestLineId,
      product_id: productId,
      qty_ordered: qty,
      qty_sample: sample ?? 0,
      note: '',
      depts: deptBlocks(depts),
    })),
    receipts: extra.receipts ?? [],
    log: [{ at: date, by_name: STAFF, text: 'Lập đơn' }, ...(extra.log ?? [])],
  }
}

let receiptId = 0
function receipt(
  code: string,
  kind: keyof typeof KIND,
  date: string,
  lineId: number,
  qty: number,
  lot: string,
  extra: Partial<MockReceipt> = {},
): MockReceipt {
  receiptId += 1
  return {
    id: receiptId,
    code,
    kind: KIND[kind],
    receipt_date: date,
    order_line_id: lineId,
    qty,
    lot_no: lot,
    mfg_date: null,
    invoice_no: '',
    invoice_date: null,
    plate_no: '',
    note: '',
    lab_sent_date: null,
    lab_back_date: null,
    lab_result: '',
    is_cancelled: false,
    ...extra,
  }
}

function lab(sent: string, back = '', result = ''): Partial<MockReceipt> {
  return { lab_sent_date: sent, lab_back_date: back || null, lab_result: result }
}

const LEGAL_31 = { state: 'Duyệt', fields: { dvsx: 'Đơn vị sản xuất 1', dvban: 'Nơi gia công 1', ctct: 'Công ty A' } }
const MATERIAL_31 = { state: 'Đủ tồn', fields: { ngaydu: '2026-12-02', madm: 'BDM-A-01', ct: 'Công thức 1', mau: 'Màu 1' } }

const order51 = order(51, '2026-12-22', 3, 2, [[2801, 6, 600, 0, { gv: { state: 'Chưa đủ TT duyệt', fields: { gc: 'Chưa có báo giá gia công mới' } } }]], {
  approval: inReview(['pl', 'nl'], '2026-12-23'),
})
order51.approval_state = 4
order51.branches = order51.branches.map((b) =>
  b.dept === 'gv'
    ? { ...b, state: 4, by_name: APPROVER.gv, at: '2026-12-24', note: 'Chưa có báo giá gia công mới' }
    : b.state === 2
      ? { ...b, state: 1 }
      : b,
)

export const ORDER_FIXTURES: MockOrder[] = [
  order(31, '2026-12-01', 1, 1, [[1201, 1, 5000, 2, { nl: MATERIAL_31, pl: LEGAL_31 }]], {
    dates: ['2026-12-03', '2026-12-05', '2026-12-18'],
    receipts: [
      receipt('PN00120', 'NTP', '2026-12-18', 3101, 3000, 'L2612-01', { mfg_date: '2026-12-17', invoice_no: '0001234', invoice_date: '2026-12-18', ...lab('2026-12-18', '2026-12-19', 'pass') }),
      receipt('PC00045', 'CK', '2026-12-20', 3101, 3000, 'L2612-01', { plate_no: '65C-000.01' }),
    ],
    log: [
      { at: '2026-12-02', by_name: STAFF, text: 'Tách dòng HH-B sang DHSX00032' },
      { at: '2026-12-03', by_name: STAFF, text: 'Ghi Ngày gửi đơn NCC 03/12/2026' },
      { at: '2026-12-18', by_name: STAFF, text: 'Nhập thành phẩm PN00120: 3.000' },
      { at: '2026-12-20', by_name: STAFF, text: 'Nhận về kho PC00045: 3.000' },
    ],
  }),
  order(32, '2026-12-02', 1, 1, [[1202, 2, 720, 0, { pl: { state: 'Chưa đủ TT duyệt', fields: { gc: 'Thiếu hồ sơ công bố' } } }]], {
    approval: inReview([], ''),
    log: [{ at: '2026-12-02', by_name: STAFF, text: 'Gửi duyệt' }],
  }),
  order(33, '2026-12-03', 2, 1, [[1301, 3, 2000]], {
    dates: ['2026-12-04', '2026-12-05', '2026-12-12'],
    closed: true,
    receipts: [
      receipt('PN00121', 'NTP', '2026-12-12', 3301, 2000, 'L1212-02', { invoice_no: '0001240', invoice_date: '2026-12-12', ...lab('2026-12-12', '2026-12-13', 'pass') }),
      receipt('PC00046', 'CK', '2026-12-14', 3301, 2000, 'L1212-02'),
    ],
    log: [{ at: '2026-12-15', by_name: STAFF, text: 'Đóng đơn' }],
  }),
  order(34, '2026-12-03', 2, 1, [[1302, 4, 960]], {
    dates: ['2026-12-05', '2026-12-06', '2026-12-15'],
    manual: ['dudk', 'Nhận đủ, Lab đạt, đủ hóa đơn', '2026-12-17'],
    receipts: [
      receipt('PN00122', 'NTP', '2026-12-15', 3401, 960, 'L1512-01', { invoice_no: '0001251', invoice_date: '2026-12-15', ...lab('2026-12-15', '2026-12-16', 'pass') }),
      receipt('PC00047', 'CK', '2026-12-17', 3401, 960, 'L1512-01'),
    ],
  }),
  order(35, '2026-12-05', 3, 2, [[1401, 5, 400]], {
    dates: ['2026-12-07', '2026-12-08', '2026-12-16'],
    manual: ['chohd', 'Đã nhận đủ hàng, nơi gia công chưa xuất hóa đơn', '2026-12-18'],
    receipts: [receipt('PN00123', 'NTP', '2026-12-16', 3501, 400, 'L1612-01'), receipt('PC00048', 'CK', '2026-12-18', 3501, 400, 'L1612-01')],
  }),
  order(36, '2026-12-05', 3, 2, [[1402, 6, 3000]], {
    dates: ['2026-12-07', '2026-12-08', '2026-12-17'],
    manual: ['chopa', 'Lab báo không đạt, chờ phương án xử lý', '2026-12-19'],
    receipts: [
      receipt('PN00124', 'NTP', '2026-12-17', 3601, 3000, 'L1712-01', { invoice_no: '0001260', invoice_date: '2026-12-17', ...lab('2026-12-17', '2026-12-19', 'fail') }),
      receipt('PC00049', 'CK', '2026-12-18', 3601, 1500, 'L1712-01'),
    ],
  }),
  order(37, '2026-12-08', 1, 1, [[1501, 1, 2000]], {
    dates: ['2026-12-10', '2026-12-11', '2026-12-20'],
    manual: ['chokq', 'Đã lấy hàng về, mẫu đang ở Lab', '2026-12-22'],
    receipts: [
      receipt('PN00125', 'NTP', '2026-12-20', 3701, 2000, 'L2012-01', { invoice_no: '0001270', invoice_date: '2026-12-20', ...lab('2026-12-20') }),
      receipt('PC00050', 'CK', '2026-12-22', 3701, 2000, 'L2012-01'),
    ],
  }),
  order(38, '2026-12-08', 2, 1, [[1502, 3, 600]], {
    dates: ['2026-12-10', '2026-12-11', '2026-12-21'],
    manual: ['sankho', 'Nơi gia công báo đã làm đủ, chờ xe', '2026-12-21'],
    receipts: [receipt('PN00126', 'NTP', '2026-12-21', 3801, 600, 'L2112-01')],
  }),
  order(39, '2026-12-10', 1, 2, [[1601, 2, 1200]], {
    dates: ['2026-12-12', '2026-12-13', '2026-12-24'],
    manual: ['dodang', 'Nơi gia công làm được một phần', '2026-12-23'],
    receipts: [receipt('PN00127', 'NTP', '2026-12-23', 3901, 500, 'L2312-01')],
  }),
  order(40, '2026-12-10', 3, 2, [[1602, 4, 480]], { dates: ['2026-12-12', '2026-12-14', '2026-12-28'] }),
  order(41, '2026-12-12', 2, 1, [[1701, 5, 600, 0, { nl: { state: 'Mua' } }]], {
    dates: ['2026-12-14'],
    manual: ['chonl', 'Chờ nguyên liệu mua về tới nơi gia công', '2026-12-15'],
  }),
  order(42, '2026-12-12', 1, 1, [[1702, 6, 1200]], { dates: ['2026-12-15'] }),
  order(43, '2026-12-15', 1, 1, [[1801, 1, 3000]]),
  order(44, '2026-12-21', 2, 1, [[1802, 3, 300, 0, { gv: { state: 'Chờ duyệt' }, sc: { state: 'Chờ duyệt' }, dl: { state: 'Chờ duyệt' }, ql: { state: 'Chờ duyệt' } }]], {
    approval: inReview(['pl', 'nl', 'vt'], '2026-12-22'),
  }),
  order(45, '2026-12-18', 3, 2, [[1901, 2, 480]], {
    dates: ['2026-12-19'],
    manual: ['tamngung', 'Nơi gia công bảo trì dây chuyền', '2026-12-21', true],
  }),
  order(46, '2026-12-18', 3, 2, [[1902, 4, 1440]], {
    manual: ['huy', 'Kinh doanh đổi kế hoạch, lên lại đơn sau', '2026-12-20', true],
  }),
  order(47, '2026-12-19', 1, 1, [[2001, 5, 200]], { manual: ['kiemnhan', 'Đang soát lại nội dung nhãn', '2026-12-22'] }),
  order(48, '2026-12-19', 2, 1, [[2002, 6, 600]], { manual: ['chokybb', 'Chờ hai bên ký biên bản nhãn', '2026-12-23'] }),
  order(49, '2026-12-14', 1, 2, [[2101, 1, 1000]], {
    dates: ['2026-12-15', '2026-12-15', '2026-12-20'],
    manual: ['tple', 'Còn 60 gói lẻ ở kho nơi gia công', '2026-12-23'],
    receipts: [
      receipt('PN00128', 'NTP', '2026-12-20', 4901, 1000, 'L2012-02', { invoice_no: '0001275', invoice_date: '2026-12-20' }),
      receipt('PN00129', 'DU', '2026-12-20', 4901, 60, 'L2012-02'),
      receipt('PC00051', 'CK', '2026-12-22', 4901, 1000, 'L2012-02'),
    ],
  }),
  order(50, '2026-12-24', 2, 1, [
    [2701, 3, 500, 0, { pl: { state: 'Chờ duyệt' }, gv: { state: 'Chờ duyệt' } }],
    [2702, 4, 720, 0, { pl: { state: 'Chờ duyệt' }, gv: { state: 'Chờ duyệt' } }],
  ], { approval: draft() }),
  order51,
  order(52, '2026-12-23', 1, 2, [[null, 2, 240, 0, { pl: { state: 'Chờ duyệt' } }]], { approval: draft(), note: 'Đơn bù, không từ yêu cầu nào' }),
]
