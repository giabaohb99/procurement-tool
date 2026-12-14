import { CrudListPage } from '@/shared/crud'
import { STOCK_DOC_CRUD_CONFIG } from '../config/stock-doc-crud'

export function StockDocListPage() {
  return <CrudListPage config={STOCK_DOC_CRUD_CONFIG} />
}
