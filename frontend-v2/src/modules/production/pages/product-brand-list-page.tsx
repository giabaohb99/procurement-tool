import { CrudListPage } from '@/shared/crud'
import { PRODUCT_BRAND_CRUD_CONFIG } from '../config/product-brand-crud'

export function ProductBrandListPage() {
  return <CrudListPage config={PRODUCT_BRAND_CRUD_CONFIG} />
}
