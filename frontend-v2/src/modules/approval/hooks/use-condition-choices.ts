import { useCallback } from 'react'

import { useSealTypes } from '@/modules/approval-seal/hooks/use-seal-types'
import { useActiveDocumentTypes } from '@/modules/document/hooks/use-document-types'
import { useCompanies } from '@/modules/hr/hooks/use-companies'
import { useDepartments } from '@/modules/hr/hooks/use-departments'
import { useStockReasons, useStockWarehouses } from '@/modules/inventory/hooks/use-stock-catalog'
import type { Employee } from '@/modules/hr/types/employee'
import type { ConditionChoice } from '@/shared/condition-builder/condition-rule'
import { WAREHOUSE_LEVEL_CODE } from '@/shared/constants/statuses'
import type { ConditionFieldDef } from '../config/condition-fields'

/**
 * Danh sách giá trị chọn được của từng ô điều kiện.
 *
 * Gom vào một hook để bộ dựng không phải biết ô nào lấy dữ liệu từ phân hệ nào.
 * Ba danh mục ở đây đều nhỏ và dùng chung khắp app nên đã nằm sẵn trong cache
 * của TanStack Query — mở bảng khai bước không sinh thêm lượt gọi mạng nào.
 */
export function useConditionChoices(employees: Employee[], entity = '') {
  const docTypes = useActiveDocumentTypes()
  //  Danh mục loại con dấu chỉ nạp khi đang khai luồng Duyệt dấu (bao-CR-579).
  const { data: sealTypes } = useSealTypes({}, { enabled: entity === 'seal_request' })
  const { data: companies } = useCompanies({ page_size: 200, is_active: true })
  const { data: departments } = useDepartments({ page_size: 500 })
  //  Kho và loại nhập xuất chỉ nạp khi đang khai luồng phiếu kho (bao-CR-810): người khai luồng loại khác có thể
  //  không có quyền đọc danh mục kho, gọi là ăn toast 403 vô cớ.
  const isStockDoc = entity === 'stock_doc'
  const { data: warehouses } = useStockWarehouses({ enabled: isStockDoc })
  const { data: stockReasons } = useStockReasons(undefined, { enabled: isStockDoc })

  return useCallback(
    (field: ConditionFieldDef): ConditionChoice[] => {
      switch (field.source) {
        case 'level':
          return (field.choices ?? []).map((item) => ({ id: item.value, label: item.label }))
        case 'doc_type':
          return docTypes.map((item) => ({ id: item.id, label: item.name, hint: item.code }))
        case 'seal_type':
          return (sealTypes?.items ?? [])
            .filter((item) => item.is_active)
            .map((item) => ({ id: item.id, label: item.name }))
        case 'company':
          return (companies?.items ?? []).map((item) => ({
            id: item.id,
            label: item.name,
            hint: item.code,
          }))
        case 'department':
          return (departments?.items ?? [])
            .filter((item) => item.is_active)
            .map((item) => ({ id: item.id, label: item.name, hint: item.code }))
        case 'employee':
          return employees.map((item) => ({
            id: item.id,
            label: item.full_name,
            hint: item.code,
          }))
        //  `warehouse_id` của bối cảnh là kho vật lý (cấp 1); kho con ghi kèm kho vật lý chứa nó.
        case 'warehouse_site':
          return (warehouses?.items ?? [])
            .filter((item) => item.is_active && item.level === WAREHOUSE_LEVEL_CODE.SITE)
            .map((item) => ({ id: item.id, label: item.name, hint: item.code }))
        case 'warehouse_sub':
          return (warehouses?.items ?? [])
            .filter((item) => item.is_active && item.level === WAREHOUSE_LEVEL_CODE.SUB)
            .map((item) => ({
              id: item.id,
              label: item.parent_name ? `${item.parent_name} › ${item.name}` : item.name,
              hint: item.code,
            }))
        case 'stock_reason':
          return (stockReasons?.items ?? [])
            .filter((item) => item.is_active)
            .map((item) => ({ id: item.id, label: item.name, hint: item.code }))
        case 'none':
          return []
      }
    },
    [
      companies?.items,
      departments?.items,
      docTypes,
      employees,
      sealTypes?.items,
      stockReasons?.items,
      warehouses?.items,
    ],
  )
}
