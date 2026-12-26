import { CrudDetailPage } from '@/shared/crud'
import { PRODUCT_BRAND_CRUD_CONFIG } from '../config/product-brand-crud'

export function ProductBrandDetailPage() {
  return <CrudDetailPage config={PRODUCT_BRAND_CRUD_CONFIG} />
}
