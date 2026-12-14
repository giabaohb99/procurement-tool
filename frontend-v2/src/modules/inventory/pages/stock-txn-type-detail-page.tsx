import { CrudDetailPage } from '@/shared/crud'
import { STOCK_TXN_TYPE_CRUD_CONFIG } from '../config/stock-txn-type-crud'

export function StockTxnTypeDetailPage() {
  return <CrudDetailPage config={STOCK_TXN_TYPE_CRUD_CONFIG} />
}
