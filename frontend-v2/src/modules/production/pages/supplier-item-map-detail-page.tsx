import { CrudDetailPage } from '@/shared/crud'
import { SUPPLIER_ITEM_MAP_CRUD_CONFIG } from '../config/supplier-item-map-crud'

export function SupplierItemMapDetailPage() {
  return <CrudDetailPage config={SUPPLIER_ITEM_MAP_CRUD_CONFIG} />
}
