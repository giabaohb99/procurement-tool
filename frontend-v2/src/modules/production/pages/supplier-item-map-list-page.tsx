import { CrudListPage } from '@/shared/crud'
import { SUPPLIER_ITEM_MAP_CRUD_CONFIG } from '../config/supplier-item-map-crud'

export function SupplierItemMapListPage() {
  return <CrudListPage config={SUPPLIER_ITEM_MAP_CRUD_CONFIG} />
}
