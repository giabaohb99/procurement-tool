import { CrudListPage } from '@/shared/crud'
import { PRODUCT_STATUS_CRUD_CONFIG } from '../config/product-status-crud'

export function ProductStatusListPage() {
  return <CrudListPage config={PRODUCT_STATUS_CRUD_CONFIG} />
}
