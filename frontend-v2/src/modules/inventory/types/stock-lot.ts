/**
 * Lô (bao-CR-810, thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 3.5, 4). Hợp đồng ở
 * `backend/app/modules/stock/lot_controller.py` (`_out`).
 */
export interface StockLot {
  id: number
  product_id: number
  product_code: string
  /** Chỉ `GET /api/stock/lots/{id}` trả. */
  product_name?: string
  lot_no: string
  /** Nơi làm ra lô (nhà cung cấp); trống là chưa ghi. */
  supplier_id: number | null
  supplier_name: string
  mfg_date: string | null
  exp_date: string | null
  cas_no: string | null
  lab_note: string | null
  is_usable: boolean
  note: string | null
  /**
   * Ngày phiếu sớm nhất của lô trong sổ kho, chỉ tính dòng trong phạm vi xem của người gọi (M2 hợp đồng quản theo lô đợt 1).
   * Chỉ `GET /api/stock/lots/{id}` trả; null là chưa có phiếu nào, máy chủ cũ không có trường này.
   */
  first_doc_date?: string | null
}

/** Thân `PATCH /api/stock/lots/{id}`: chỉ gửi ô đổi. */
export type StockLotPatch = Partial<
  Pick<StockLot, 'lot_no' | 'supplier_id' | 'mfg_date' | 'exp_date' | 'cas_no' | 'lab_note' | 'is_usable' | 'note'>
>

/** Ai chọn lô của dòng phiếu (`LotSource` ở `backend/app/core/stock_codes.py`). */
export const LOT_SOURCE = { NONE: 0, USER: 1, AUTO: 2 } as const

/** Một lô trong kết quả `GET /api/stock/lots/match`. */
export interface LotMatchItem {
  id: number
  lot_no: string
  /** Nơi làm ra; chưa ghi thì `null`. */
  supplier: { id: number; name: string } | null
  exp_date: string | null
}

/**
 * Các lô của mã khớp số lô vừa gõ (plan 261229 mục 4, 6). `exact`: cùng số lô, không phân biệt hoa thường và khoảng trắng thừa, của
 * MỌI nơi làm ra. `similar`: chỉ khác dấu gạch, dấu chấm, khoảng trắng.
 */
export interface LotMatch {
  exact: LotMatchItem[]
  similar: LotMatchItem[]
}
