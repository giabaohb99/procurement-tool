import { useEffect, useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { CrudListPage } from '@/shared/crud'
import { PRODUCT_CRUD_CONFIG } from '../config/product-crud'
import { migrateLegacyIsActive } from '../utils/migrate-legacy-is-active'

export function ProductListPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  useEffect(() => {
    const next = migrateLegacyIsActive(searchParams)
    if (next) setSearchParams(next, { replace: true })
  }, [searchParams, setSearchParams])
  //  Thiếu `legal_name.read` thì máy chủ trả tình trạng pháp lý là null: để nguyên cột thì cả cột là dấu gạch, đọc ra *chưa có giấy tờ*.
  const { can } = usePermission()
  const canLegal = can('legal_name', 'read')
  const config = useMemo(
    () => (canLegal ? PRODUCT_CRUD_CONFIG : { ...PRODUCT_CRUD_CONFIG, columns: PRODUCT_CRUD_CONFIG.columns.filter((c) => c.key !== 'legal_display') }),
    [canLegal],
  )
  return <CrudListPage config={config} />
}
