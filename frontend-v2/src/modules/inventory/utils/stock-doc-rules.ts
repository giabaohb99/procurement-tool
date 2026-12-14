import { STOCK_DIRECTION_CODE, STOCK_TXN_GROUP_CODE } from '@/shared/constants/statuses'
import type { StockDocLine, StockTxnType } from '../types/stock-doc'

/** Dòng trống mới của bảng dòng phiếu kho. */
export const EMPTY_LINE: StockDocLine = { product_code: '', product_name: '', unit: '', qty: '', unit_price: '', note: '' }

/**
 * Kho nào cần khai theo loại giao dịch: xuất cần kho xuất, nhập cần kho nhập, chuyển kho cần cả hai. Chuyển công ty chỉ cần
 * một kho (hàng không rời kho, chỉ đổi công ty sở hữu).
 */
export function warehouseNeeds(tt?: Pick<StockTxnType, 'direction' | 'is_transfer' | 'is_company_transfer'>) {
  if (!tt) return { from: false, to: false }
  if (tt.is_company_transfer) return { from: true, to: false }
  return {
    from: tt.is_transfer || tt.direction === STOCK_DIRECTION_CODE.OUT,
    to: tt.is_transfer || tt.direction === STOCK_DIRECTION_CODE.IN,
  }
}

/** Loại dùng được cho phiếu tay: không phải xuất theo đơn, không phải nửa nhập của chuyển kho / chuyển công ty (hệ tự sinh). */
export function isManualTxnType(tt: StockTxnType) {
  return (
    tt.is_active &&
    tt.txn_group !== STOCK_TXN_GROUP_CODE.ISSUE_ORDER &&
    !((tt.is_transfer || tt.is_company_transfer) && tt.direction === STOCK_DIRECTION_CODE.IN)
  )
}

/** Phiếu có nhập đơn giá trên dòng không: phiếu nhập thường và phiếu chuyển công ty (giá chuyển); xuất / chuyển kho thì không. */
export function needsPrice(tt?: Pick<StockTxnType, 'direction' | 'is_transfer' | 'is_company_transfer'>) {
  if (!tt) return false
  if (tt.is_company_transfer) return true
  return !tt.is_transfer && tt.direction === STOCK_DIRECTION_CODE.IN
}
