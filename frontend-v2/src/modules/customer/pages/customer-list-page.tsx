import { CrudListPage } from '@/shared/crud'
import { CUSTOMER_CRUD_CONFIG } from '../config/customer-crud'

export function CustomerListPage() {
  return <CrudListPage config={CUSTOMER_CRUD_CONFIG} />
}
