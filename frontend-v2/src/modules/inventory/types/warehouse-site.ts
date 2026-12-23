/**
 * Mô hình kho ba cấp (bao-CR-810, plan 261212 mục 2): Kho tổng (cấp 0) · kho vật lý (cấp 1) · kho con (cấp 2).
 *
 * Kiểu dưới khớp đúng lớp Pydantic ở `backend/app/modules/stock/warehouse_schema.py` (mô tả: `doc/erp/kho/tai-lieu-ky-thuat/api.md`
 * mục 2): `SubOut`, `SiteOut`, `WarehouseTreeOut`, `SiteMatrixOut`, `SiteMatrixRow`, `SubStockRow`, `SiteKpi`, và bốn lớp vào
 * `SiteCreate`, `SiteUpdate`, `SubCreate`, `SubUpdate`. Trường tiền là `null` khi người xem thiếu `stock_value.read` (máy chủ tự bỏ).
 */

import type { UnitQty } from './stock-matrix'

/** Một kho con (`SubOut`): một ngăn trong kho vật lý, một cột tồn. Chỉ cấp này có tồn và nhận phiếu. */
export interface SubWarehouse {
  id: number
  code: string
  name: string
  /** Loại kho con, bộ `sub_warehouse_kind` (1 Dùng được, 2 Chờ kiểm, 3 Lỗi, 4 Giữ hộ, 5 Chờ hủy). */
  sub_kind: number
  sub_kind_label?: string
  /** Thứ tự cột trong bảng tồn của kho vật lý. */
  sort_order: number
  is_active: boolean
  /** Có tính vào tồn tại kho / kho tổng: máy suy từ loại, màn chỉ hiện chữ xám. */
  counted: boolean
  /** Mã kho kế toán cũ của kho con: chỉ xem (bao-CR-810 rút gọn kho con, mã Misa khai một lần ở kho vật lý). */
  misa_code: string
  /** Mã liên kết của kho con; trống thì dùng của kho vật lý. */
  alias: string
  /** Phân loại hàng kho con nhận (plan 0.4 M1): máy chủ không đọc nữa từ bao-CR-810 rút gọn kho con, luôn rỗng; giữ tới CR dọn. */
  item_group_ids: number[]
  item_group_names: string[]
  /** Sai thì gắn nhãn *Chưa bật sổ* (kho cũ chưa chuyển dữ liệu). Chỉ máy bật; màn không có ô sửa. */
  uses_stock_ledger: boolean
  /** Còn dòng tồn khác 0. */
  has_stock: boolean
  /** Đã có phiếu: không xóa, khóa mã và loại. */
  has_docs: boolean
  /** Số mã đang có tồn khác 0 ở kho con này. Máy chủ cũ chưa trả thì vắng: màn quay về *Có hàng* / *Trống* theo `has_stock`. */
  item_count?: number
}

/** Bốn kiểu dòng của cây kho. */
export type SiteKind = 'total' | 'site' | 'transit' | 'port'

/** Một kho vật lý, một kho hệ thống, hoặc dòng Kho tổng (`SiteOut`). */
export interface WarehouseSite {
  id: number
  code: string
  name: string
  /** Loại địa điểm, bộ `warehouse_type` (1 Nhà máy, 2 Nơi gia công, 3 Thương mại, 4 Đang vận chuyển, 5 Kho cảng). */
  warehouse_type: number
  warehouse_type_label: string
  kind: SiteKind
  /** Kho tổng, Đang vận chuyển, Kho cảng: máy tạo, không sửa, không xóa. */
  is_system: boolean
  is_active: boolean
  company_id: number | null
  company_name: string
  /** Nhà cung cấp gia công (chỉ nơi gia công). */
  supplier_id: number | null
  supplier_name: string
  /** Mã kho bên kế toán. */
  misa_code: string
  /** Mã liên kết: mã cũ, tên gọi khác, cách nhau dấu phẩy. */
  alias: string
  address: string
  ward: string
  province: string
  contact_name: string
  contact_phone: string
  contact_email: string
  receiving_hours: string
  /** Ghi chú giao hàng: hiện cho nhà cung cấp và tài xế khi giao tới kho. */
  note: string
  subs: SubWarehouse[]
  /** Số mã còn hàng (tồn tại kho khác 0). `null` khi người xem thiếu `stock.read` (tệp 05 mục 4.1; chờ máy chủ trả). */
  item_count: number | null
  /** Số mã thiếu so với mức tối thiểu của kho vật lý; `null` như `item_count`. */
  short_count: number | null
  /** Giá trị tồn tại kho; `null` khi thiếu quyền. */
  value: number | null
}

/** Kết quả `GET /api/stock/warehouse-tree` (`WarehouseTreeOut`). */
export interface WarehouseTree {
  /** Dòng Kho tổng (`subs` rỗng; số mã, số thiếu theo mức kho tổng). */
  total: WarehouseSite
  /** Kho vật lý thường. */
  sites: WarehouseSite[]
  /** Hai kho hệ thống: Đang vận chuyển, Kho cảng. */
  system_sites: WarehouseSite[]
}

/** Một cột số của bảng tồn (`ColumnOut`); ở màn 2 mỗi cột là một kho con. Khóa trong `by_sub` là `String(id)`. */
export interface StockColumn {
  id: number
  code: string
  name: string
  kind: 'site' | 'transit' | 'port' | 'sub'
  sub_kind: number | null
  counted: boolean
}

/** Các trường mã hàng đứng đầu mọi dòng bảng tồn (`ProductCols`). */
interface ProductCols {
  product_id: number
  product_code: string
  product_name: string
  brand_id: number | null
  brand_name: string
  unit_name: string
  group_name: string
  /** Loại mã (`ITEM_ROLE`, 0 chưa phân loại); vắng ở máy chủ cũ. */
  item_role?: number
}

/** Một mã ở bảng tồn của kho vật lý, cách xem *tất cả kho con* (`SiteMatrixRow`). */
export interface SiteMatrixRow extends ProductCols {
  /** Số theo kho con, khóa là id kho con (chuỗi); kho con không có hàng thì vắng khóa. */
  by_sub: Record<string, number>
  /** Tồn tại kho = Dùng được + Chờ kiểm + Lỗi. */
  on_hand_qty: number
  usable_qty: number
  pending_qc_qty: number
  defect_qty: number
  /** Không cộng vào tồn tại kho. */
  scrap_qty: number
  /** Giữ hộ: không cộng, không giá trị. */
  held_qty: number
  /** *Đang tới*: hàng thường của phiếu gửi tới kho này chưa nhận, cộng Kho cảng › Hàng về cảng có kho đích này. */
  arriving_qty: number
  /** *ĐMH đang về* kho này: không cộng vào tồn nào. `null` khi người xem thiếu `purchase_order.read` (xem `can_see_incoming`). */
  incoming_qty: number | null
  /** Phần đặt theo đơn vị chưa đổi được sang đơn vị tồn, không cộng vào `incoming_qty`. */
  incoming_unconverted?: UnitQty[]
  /** Mức tối thiểu ở kho vật lý; `null` là chưa đặt mức. */
  min_qty: number | null
  /** `min_qty` là mức chung của mã, không phải mức của thương hiệu dòng này: màn ghi thêm *(mức chung)*. */
  level_common?: boolean
  /** *Thiếu so với mức* = mức − (dùng được + đang tới), máy chủ tính sẵn; `null` khi chưa đặt mức hoặc không thiếu. */
  short_qty: number | null
  avg_cost: number | null
  /** Tồn tại kho × giá bình quân, không gồm VAT. */
  value: number | null
  scrap_value: number | null
}

/** `?sub_id=`: tồn riêng một kho con, mỗi dòng tồn một dòng (thương hiệu, tình trạng, lô, chủ hàng) — `SubStockRow`. */
export interface SubStockRow extends ProductCols {
  /** Bộ `stock_condition`. */
  condition: number
  /** Công ty của dòng tồn: một kho con có thể giữ hàng của nhiều công ty, mỗi công ty một dòng. */
  company_id: number | null
  /** Lô của dòng tồn; `null` là không theo lô. Máy chủ luôn gửi. */
  lot_id: number | null
  lot_code: string
  /** Hạn dùng của lô (thiết kế lô 08 mục 3.3); trống là không lô hoặc lô chưa ghi hạn. Vắng ở máy chủ cũ. */
  exp_date?: string | null
  /** Bộ `stock_owner`. */
  owner_type: number
  /** Chủ hàng cụ thể (khách, nơi gia công); 0 là hàng của mình. Cùng `owner_type` khác `owner_id` là hai dòng tồn. */
  owner_id: number
  /**
   * Tên chủ hàng (`7facc5b9e`): của mình là tên công ty của dòng, nơi gia công là tên nhà cung cấp, khách (chưa có danh mục)
   * hoặc không tra được thì trống. Vắng ở máy chủ cũ.
   */
  owner_name?: string
  qty: number
  avg_cost: number | null
  value: number | null
  last_in_date: string | null
  last_out_date: string | null
  /**
   * Phiếu và lý do của lần vào gần nhất của dòng tồn này (tệp 05 D6). Máy chủ đã lọc cùng công ty với dòng, trong phạm vi `stock`
   * của người xem, bỏ phiếu đã hủy; giao diện không lọc lại. Vắng hết thì ô để trống.
   */
  last_in_doc_id?: number | null
  last_in_doc_code?: string
  last_in_reason?: string
}

/** Sáu ô số của màn chi tiết kho vật lý (`SiteKpi`). */
export interface SiteKpi {
  items_in_stock: number
  /** Giá trị tồn tại kho; `null` khi thiếu quyền. */
  value: number | null
  defect_items: number
  pending_qc_items: number
  short_items: number
  /** Phiếu gửi tới kho này chưa nhận đủ. */
  arriving_docs: number
}

/** Tổng theo một đơn vị (`UnitTotal`). */
export interface UnitTotalOut {
  unit_name: string
  qty: number
}

/** Một Phân loại trong dòng gom (`RoleGroupSummary`); `item_group` trống là mã chưa có Phân loại. */
export interface RoleGroupSummary {
  item_group: string
  totals: UnitTotalOut[]
  item_count: number
}

/**
 * Một mục dòng gom đầu màn kho vật lý (`RoleSummary`, bao-CR-810 rút gọn kho con, plan 261216 mục 3.5): Loại mã → Phân loại,
 * cộng phần **Dùng được** theo đơn vị (khác đơn vị thì tách), tính trên dòng đã lọc.
 */
export interface RoleSummary {
  item_role: number
  item_role_label: string
  totals: UnitTotalOut[]
  item_count: number
  groups: RoleGroupSummary[]
}

/** Kết quả `GET /api/stock/sites/{id}/matrix` (`SiteMatrixOut`). Có `sub_id` thì `items` là `SubStockRow`. */
export interface SiteMatrixResult<Row> {
  site: WarehouseSite
  /** Thứ tự cột kho con; bỏ ngăn đã tắt không còn tồn (bao-CR-810 rút gọn kho con). */
  subs: StockColumn[]
  items: Row[]
  total: number
  kpi: SiteKpi
  /** Dòng gom theo Loại mã; rỗng khi xem riêng một kho con. Vắng ở máy chủ cũ. */
  role_summary?: RoleSummary[]
  can_see_value: boolean
  /** *Chưa được giao kho nào* (bao-CR-810 cụm b): phạm vi `stock` chỉ của mình mà chưa được giao kho; còn lại `null`. */
  scope_message?: string | null
  /** `false`: người xem thiếu `purchase_order.read`, `incoming_qty` là `null` (ghi *—*, không ghi 0). Vắng coi như `true`. */
  can_see_incoming?: boolean
}

/** Phần địa chỉ và liên hệ dùng chung của `SiteCreate` / `SiteUpdate`. */
interface SiteContactPayload {
  address: string
  ward: string
  province: string
  contact_name: string
  contact_phone: string
  contact_email: string
  receiving_hours: string
  note: string
}

/** `POST /api/stock/sites` (`SiteCreate`). Hộp Thêm kho gửi `subs` là bảng kho con đã sửa (tệp 05 mục 4.4). */
export interface SiteCreatePayload extends SiteContactPayload {
  code: string
  name: string
  /** Chỉ 1 Nhà máy, 2 Nơi gia công, 3 Thương mại. */
  warehouse_type: number
  company_id: number | null
  /** Bắt buộc khi là Nơi gia công. */
  supplier_id: number | null
  misa_code: string
  alias: string
  /** Bảng kho con của hộp tạo (`SiteSubIn`); vắng hoặc rỗng thì máy tạo theo mẫu của loại địa điểm. */
  subs?: SiteSubPayload[]
}

/** Một kho con trong thân tạo kho vật lý (`SiteSubIn`). Mã trống thì máy gợi ý. Không có mã kế toán, mã liên kết. */
export interface SiteSubPayload {
  code: string
  name: string
  sub_kind: number
  sort_order: number
  /** Máy chủ bỏ qua từ bao-CR-810 rút gọn kho con; giao diện luôn gửi rỗng. */
  item_group_ids: number[]
}

/** `PATCH /api/stock/sites/{id}` (`SiteUpdate`). Không đổi mã, không đổi loại địa điểm. */
export interface SiteUpdatePayload extends SiteContactPayload {
  name: string
  company_id: number | null
  supplier_id: number | null
  misa_code: string
  alias: string
  is_active: boolean
}

/** `POST /api/stock/sites/{id}/subs` (`SubCreate`). Mã trống thì máy gợi ý. */
export interface SubCreatePayload {
  code: string
  name: string
  sub_kind: number
  sort_order: number
  misa_code: string
  alias: string
  item_group_ids: number[]
}

/** `PATCH /api/stock/subs/{id}` (`SubUpdate`): chỉ gửi ô đổi. `item_group_ids` gửi lên là THAY cả bộ. */
export type SubUpdatePayload = Partial<SubCreatePayload & { is_active: boolean }>

/**
 * Thân gửi của *Kiểm xong* (plan 0.3 mục 4.5): giao diện chỉ gửi hai số, máy chủ tự lập phiếu chuyển phần đạt sang kho con
 * Dùng được, phần không đạt sang kho con Lỗi. Đường và thân CHƯA có trong hợp đồng: tạm đặt, nhận diện dòng tồn bằng đủ bốn
 * khóa của `SubStockRow` (mã, thương hiệu, lô, chủ hàng).
 */
export interface QcDonePayload {
  product_id: number
  brand_id: number | null
  lot_code: string
  owner_type: number
  passed_qty: number
  failed_qty: number
}

/** Một dòng gán thủ kho với kho (mục 4.1; đường `/api/stock/sites/{id}/keepers`, bao-CR-810 cụm b). */
export interface WarehouseKeeper {
  id: number
  /** Kho của dòng gán: kho vật lý, hoặc kho con với dòng gán cũ chưa dời lên. */
  warehouse_id: number
  /** Tên kho của dòng gán (đường theo kho vật lý trả; vắng thì màn không ghi tên kho con). */
  warehouse_name?: string
  user_id: number
  user_name: string
  /** Trống là nhận hàng của mọi công ty. */
  company_id: number | null
  company_name: string
  note: string
}

export interface WarehouseKeeperInput {
  user_id: number
  company_id: number | null
  note: string
}
