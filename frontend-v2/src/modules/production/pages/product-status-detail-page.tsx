import { CrudDetailPage } from '@/shared/crud'
import { PRODUCT_STATUS_CRUD_CONFIG } from '../config/product-status-crud'

export function ProductStatusDetailPage() {
  return <CrudDetailPage config={PRODUCT_STATUS_CRUD_CONFIG} />
}
