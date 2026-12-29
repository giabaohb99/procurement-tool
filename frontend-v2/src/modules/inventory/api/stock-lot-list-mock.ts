import type {
  LotDetail,
  LotListItem,
  LotListParams,
  LotListResult,
  LotMove,
  LotMovesPage,
  LotMovesQuery,
} from '../types/stock-lot-list'
import { daysUntil, EXPIRY_SOON_DAYS } from '../utils/lot-expiry'
import { todayIso } from '../utils/stock-doc-form'

/**
 * Dữ liệu mẫu của màn Lô hàng đợt 1, dựng theo hợp đồng mục 6 trong lúc máy chủ (Agent 5) chưa có đường. Đủ ca của mục 8: một
 * lô ở hai kho, hết hạn, sắp hết hạn, chưa ghi hạn, không dùng được, hết hàng, hai nơi làm ra trùng số lô, lô có seri, lô có
 * hơn 10 phiếu. Hạn dùng tính lệch từ hôm nay để tình trạng không đổi theo ngày chạy. Chỉ mã DEMO, không tên khách hàng.
 */

interface MockLot {
  id: number
  lot_no: string
  product: LotListItem['product']
  supplier: LotListItem['supplier']
  company_id: number
  mfg_offset: number | null
  exp_offset: number | null
  sites: { id: number; name: string; qty: number }[]
  serial_count: number
  is_usable: boolean
  move_count: number
}

const SITE_CT = { id: 5, name: 'Kho DEMO Cần Thơ' }
const SITE_HCM = { id: 7, name: 'Kho DEMO Hồ Chí Minh' }
const SUP_A = { id: 9, name: 'Nơi làm ra DEMO A' }
const SUP_B = { id: 10, name: 'Nơi làm ra DEMO B' }
const product = (id: number, code: string, name: string, unit = 'Cái') => ({ id, code, name, unit })
const NAP = product(5, 'DEMO-NAP01', 'Nắp chai DEMO 28mm')
const CHAI = product(6, 'DEMO-CHAI01', 'Chai nhựa DEMO 500ml')
const BOT = product(8, 'DEMO-BOT01', 'Bột nguyên liệu DEMO', 'Kg')
const MAY = product(11, 'DEMO-MAY01', 'Máy đo DEMO', 'Cái')

const LOTS: MockLot[] = [
  { id: 1, lot_no: 'DEMO-L01', product: NAP, supplier: SUP_A, company_id: 1, mfg_offset: -200, exp_offset: 12,
    sites: [{ ...SITE_CT, qty: 297 }], serial_count: 0, is_usable: true, move_count: 25 },
  { id: 2, lot_no: 'DEMO-L02', product: NAP, supplier: SUP_A, company_id: 1, mfg_offset: -100, exp_offset: 400,
    sites: [{ ...SITE_CT, qty: 120 }, { ...SITE_HCM, qty: 80 }], serial_count: 0, is_usable: true, move_count: 3 },
  { id: 3, lot_no: 'DEMO-L03', product: CHAI, supplier: SUP_B, company_id: 1, mfg_offset: -400, exp_offset: -5,
    sites: [{ ...SITE_HCM, qty: 40 }], serial_count: 0, is_usable: true, move_count: 2 },
  { id: 4, lot_no: 'DEMO-L04', product: CHAI, supplier: null, company_id: 2, mfg_offset: null, exp_offset: null,
    sites: [{ ...SITE_CT, qty: 15 }], serial_count: 0, is_usable: true, move_count: 1 },
  { id: 5, lot_no: 'DEMO-L05', product: BOT, supplier: SUP_A, company_id: 1, mfg_offset: -30, exp_offset: 25,
    sites: [{ ...SITE_CT, qty: 12.5 }], serial_count: 0, is_usable: false, move_count: 2 },
  { id: 6, lot_no: 'DEMO-L06', product: BOT, supplier: SUP_B, company_id: 2, mfg_offset: -60, exp_offset: 300,
    sites: [], serial_count: 0, is_usable: true, move_count: 2 },
  //  Cùng số lô với lô 7 nhưng khác nơi làm ra (mục 8, ca trùng số lô).
  { id: 7, lot_no: 'DEMO-L07', product: BOT, supplier: SUP_A, company_id: 1, mfg_offset: -10, exp_offset: 700,
    sites: [{ ...SITE_HCM, qty: 50 }], serial_count: 0, is_usable: true, move_count: 1 },
  { id: 8, lot_no: 'DEMO-L07', product: BOT, supplier: SUP_B, company_id: 1, mfg_offset: -15, exp_offset: 650,
    sites: [{ ...SITE_CT, qty: 30 }], serial_count: 0, is_usable: true, move_count: 1 },
  { id: 9, lot_no: 'DEMO-S01', product: MAY, supplier: SUP_B, company_id: 1, mfg_offset: -90, exp_offset: null,
    sites: [{ ...SITE_CT, qty: 3 }], serial_count: 3, is_usable: true, move_count: 2 },
]

function addDays(offset: number | null): string | null {
  if (offset === null) return null
  const date = new Date(`${todayIso()}T00:00:00`)
  date.setDate(date.getDate() + offset)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

function notFound(): never {
  throw Object.assign(new Error('Không tìm thấy lô'), {
    response: { status: 404, data: { message: 'Không tìm thấy lô' } },
  })
}

const delay = () => new Promise((resolve) => setTimeout(resolve, 0))

function toItem(lot: MockLot, warehouseId?: number): LotListItem {
  const exp = addDays(lot.exp_offset)
  const sites = lot.sites.filter((site) => site.qty > 0)
  const qty = (warehouseId ? sites.filter((site) => site.id === warehouseId) : sites).reduce((sum, site) => sum + site.qty, 0)
  return {
    id: lot.id,
    lot_no: lot.lot_no,
    product: lot.product,
    supplier: lot.supplier,
    mfg_date: addDays(lot.mfg_offset),
    exp_date: exp,
    days_left: daysUntil(exp),
    qty,
    sites,
    site_count: sites.length,
    serial_count: lot.serial_count,
    is_usable: lot.is_usable,
  }
}

function matchesState(item: LotListItem, state: LotListParams['state']): boolean {
  switch (state) {
    case 'in_stock':
      return item.qty > 0
    case 'expiring':
      return item.qty > 0 && item.days_left !== null && item.days_left >= 0 && item.days_left <= EXPIRY_SOON_DAYS
    case 'expired':
      return item.qty > 0 && item.days_left !== null && item.days_left < 0
    case 'unusable':
      return item.qty > 0 && !item.is_usable
    case 'no_expiry':
      return item.exp_date === null
    default:
      return true
  }
}

/** Có khoảng thì ngày trống bị loại; tính cả hai đầu. */
function inRange(date: string | null, from?: string, to?: string): boolean {
  if (!from && !to) return true
  if (!date) return false
  return (!from || date >= from) && (!to || date <= to)
}

/** Vắng là hạn gần nhất trước (mục 3.1). Giá trị trống luôn nằm cuối, bằng nhau thì theo id (mục 5.2). */
function sortLots(sort = 'exp_date') {
  const desc = sort.startsWith('-')
  const key = desc ? sort.slice(1) : sort
  const pick = (item: LotListItem): string | number | null => {
    if (key === 'lot_no') return item.lot_no
    if (key === 'product_code') return item.product.code
    if (key === 'mfg_date') return item.mfg_date
    if (key === 'qty') return item.qty
    return item.exp_date
  }
  return (a: LotListItem, b: LotListItem) => {
    const left = pick(a)
    const right = pick(b)
    if (left === null || right === null) return left === right ? a.id - b.id : left === null ? 1 : -1
    const order = typeof left === 'number' && typeof right === 'number' ? left - right : String(left).localeCompare(String(right))
    return (desc ? -order : order) || a.id - b.id
  }
}

export async function mockListLots(params: LotListParams): Promise<LotListResult> {
  await delay()
  const q = params.q?.trim().toLowerCase()
  const base = LOTS.filter(
    (lot) =>
      (!params.company_id || lot.company_id === params.company_id) &&
      (!params.supplier_id || lot.supplier?.id === params.supplier_id) &&
      (!params.product_id || lot.product.id === params.product_id) &&
      (!params.warehouse_id || lot.sites.some((site) => site.id === params.warehouse_id)) &&
      (!q || [lot.lot_no, lot.product.code, lot.product.name].some((text) => text.toLowerCase().includes(q))),
  )
    .map((lot) => toItem(lot, params.warehouse_id))
    .filter((item) => inRange(item.exp_date, params.exp_from, params.exp_to) && inRange(item.mfg_date, params.mfg_from, params.mfg_to))
  const summary = {
    in_stock: base.filter((item) => matchesState(item, 'in_stock')).length,
    expiring: base.filter((item) => matchesState(item, 'expiring')).length,
    expired: base.filter((item) => matchesState(item, 'expired')).length,
    unusable: base.filter((item) => matchesState(item, 'unusable')).length,
  }
  const rows = base
    .filter((item) => (params.include_empty || item.qty > 0) && matchesState(item, params.state))
    .sort(sortLots(params.sort))
  const page = params.page ?? 1
  const pageSize = params.page_size ?? 20
  return {
    items: rows.slice((page - 1) * pageSize, page * pageSize),
    total: rows.length,
    page,
    page_size: pageSize,
    summary,
  }
}

export async function mockLotDetail(id: number): Promise<LotDetail> {
  await delay()
  const lot = LOTS.find((row) => row.id === id) ?? notFound()
  const balances = lot.sites
    .filter((site) => site.qty > 0)
    .map((site) => ({
      site: { id: site.id, name: site.name },
      warehouse: { id: site.id * 10 + 1, name: 'Dùng được' },
      condition: lot.is_usable ? 1 : 2,
      condition_label: lot.is_usable ? 'Dùng được' : 'Lỗi',
      brand: { id: 1, name: 'DEMO' },
      company: { id: lot.company_id, name: lot.company_id === 1 ? 'Công ty DEMO 1' : 'Công ty DEMO 2' },
      qty: site.qty,
      serial_count: lot.serial_count,
      counted: true,
    }))
  //  Lô 2 có thêm phần ở ngăn Chờ hủy: liệt kê nhưng không cộng vào tồn (mục 9 điểm 2).
  if (lot.id === 2) {
    balances.push({ ...balances[0], warehouse: { id: 59, name: 'Chờ hủy' }, condition: 2, condition_label: 'Lỗi', qty: 10, serial_count: 0, counted: false })
  }
  return {
    id: lot.id,
    product_id: lot.product.id,
    product_code: lot.product.code,
    product_name: lot.product.name,
    lot_no: lot.lot_no,
    supplier_id: lot.supplier?.id ?? null,
    supplier_name: lot.supplier?.name ?? '',
    mfg_date: addDays(lot.mfg_offset),
    exp_date: addDays(lot.exp_offset),
    cas_no: null,
    lab_note: lot.is_usable ? null : 'Lab trả về: ẩm',
    is_usable: lot.is_usable,
    note: null,
    first_doc_date: addDays(-60),
    qty_total: balances.filter((row) => row.counted).reduce((sum, row) => sum + row.qty, 0),
    balances,
    can_edit: true,
  }
}

/** Phiếu của lô, mới nhất trước; *Tồn sau* tính theo thứ tự thời gian nên đúng ở mọi trang. */
function lotMoves(lot: MockLot): LotMove[] {
  const finalQty = lot.sites.reduce((sum, site) => sum + site.qty, 0)
  const out: LotMove[] = []
  //  Lô 2: phiếu chuyển 10 sang ngăn Chờ hủy ra hai dòng; dòng vào Chờ hủy không tính, Tồn sau giữ nguyên (L-4).
  const scrapped = lot.id === 2 ? 10 : 0
  if (scrapped) {
    const site = lot.sites[0] ?? { ...SITE_CT, qty: 0 }
    const move = { doc_id: lot.id * 100 + 50, doc_code: `PK-DEMO-${String(lot.id * 100 + 50).padStart(5, '0')}`, doc_date: addDays(0) ?? '', reason: 'Chuyển chờ hủy' }
    out.push(
      { ...move, id: lot.id * 1000 + 2, warehouse: { id: site.id * 10 + 9, name: `${site.name} › Chờ hủy` }, qty_in: scrapped, qty_out: 0, balance_after: finalQty, counted: false },
      { ...move, id: lot.id * 1000 + 1, warehouse: { id: site.id * 10 + 1, name: `${site.name} › Dùng được` }, qty_in: 0, qty_out: scrapped, balance_after: finalQty, counted: true },
    )
  }
  let balance = finalQty + scrapped
  for (let i = 0; i < lot.move_count; i += 1) {
    const isFirst = i === lot.move_count - 1
    const qtyOut = isFirst ? 0 : 5
    const qtyIn = isFirst ? balance : 0
    out.push({
      doc_id: lot.id * 100 + (lot.move_count - i),
      doc_code: `PK-DEMO-${String(lot.id * 100 + lot.move_count - i).padStart(5, '0')}`,
      doc_date: addDays(-i) ?? '',
      reason: isFirst ? 'Nhập mua hàng' : 'Xuất dùng',
      warehouse: { id: (lot.sites[0]?.id ?? SITE_CT.id) * 10 + 1, name: `${lot.sites[0]?.name ?? SITE_CT.name} › Dùng được` },
      qty_in: qtyIn,
      qty_out: qtyOut,
      balance_after: balance,
      counted: true,
    })
    balance = balance + qtyOut - qtyIn
  }
  return out
}

export async function mockLotMoves(id: number, page = 1, pageSize = 10, query: LotMovesQuery = {}): Promise<LotMovesPage> {
  await delay()
  const lot = LOTS.find((row) => row.id === id) ?? notFound()
  const rows = lotMoves(lot).filter((row) => inRange(row.doc_date, query.date_from, query.date_to))
  if (query.sort && query.sort !== '-doc_date') {
    const desc = query.sort.startsWith('-')
    const key = (desc ? query.sort.slice(1) : query.sort) as 'doc_date' | 'doc_code' | 'qty_in' | 'qty_out'
    rows.sort((a, b) => {
      const order = typeof a[key] === 'number' ? Number(a[key]) - Number(b[key]) : String(a[key]).localeCompare(String(b[key]))
      return (desc ? -order : order) || a.doc_id - b.doc_id
    })
  }
  return { items: rows.slice((page - 1) * pageSize, page * pageSize), total: rows.length, page, page_size: pageSize }
}
