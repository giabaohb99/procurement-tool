import { CrudListPage } from '@/shared/crud'
import { STOCK_TXN_TYPE_CRUD_CONFIG } from '../config/stock-txn-type-crud'

export function StockTxnTypeListPage() {
  return <CrudListPage config={STOCK_TXN_TYPE_CRUD_CONFIG} />
}
