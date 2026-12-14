import { CrudDetailPage } from '@/shared/crud'
import { PRODUCT_GROUP_CRUD_CONFIG } from '../config/product-group-crud'

export function ProductGroupDetailPage() {
  return <CrudDetailPage config={PRODUCT_GROUP_CRUD_CONFIG} />
}
