import { useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'

import { CrudListPage } from '@/shared/crud'
import { PRODUCT_CRUD_CONFIG } from '../config/product-crud'
import { migrateLegacyIsActive } from '../utils/migrate-legacy-is-active'

export function ProductListPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  useEffect(() => {
    const next = migrateLegacyIsActive(searchParams)
    if (next) setSearchParams(next, { replace: true })
  }, [searchParams, setSearchParams])
  return <CrudListPage config={PRODUCT_CRUD_CONFIG} />
}
