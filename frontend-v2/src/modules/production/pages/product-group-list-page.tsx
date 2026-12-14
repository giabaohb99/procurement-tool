import { CrudListPage } from '@/shared/crud'
import { PRODUCT_GROUP_CRUD_CONFIG } from '../config/product-group-crud'

export function ProductGroupListPage() {
  return <CrudListPage config={PRODUCT_GROUP_CRUD_CONFIG} />
}
