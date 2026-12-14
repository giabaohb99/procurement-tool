import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { createSelectionColumn, type DataTableColumn } from '@/shared/data-table'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { isSupplierCodeSelectable } from '../utils/supplier-code-actions'

/**
 * Tick chọn cặp để duyệt cả lô (tab và màn Duyệt dùng chung). Chỉ dòng *Chờ duyệt* tick được và chỉ khi có `product.approve`;
 * `selectedIds` chỉ đếm dòng ĐANG HIỆN trên trang và còn chờ duyệt (dòng vừa được duyệt / sửa xong tự rơi khỏi lô).
 * Trả `selectionColumn = null` khi người xem không duyệt được.
 */
export function useSupplierCodeSelection(rows: ProductSupplierCode[] | undefined) {
  const { can } = usePermission()
  const { selectedIds: raw, toggleRow, toggleAllOnPage, clear } = useRowSelection()
  const selectableRows = useMemo(() => (rows ?? []).filter((r) => isSupplierCodeSelectable(r, can)), [rows, can])
  const selectableIds = useMemo(() => selectableRows.map((r) => r.id), [selectableRows])
  const selectedIds = useMemo(() => selectableIds.filter((id) => raw.has(id)), [selectableIds, raw])

  const selectionColumn = useMemo<DataTableColumn<ProductSupplierCode> | null>(() => {
    if (selectableIds.length === 0) return null
    const base = createSelectionColumn<ProductSupplierCode>({
      getRowId: (r) => r.id,
      selectedIds: raw,
      onToggleRow: toggleRow,
      onToggleAllOnPage: () => toggleAllOnPage(selectableIds),
      allOnPageSelected: selectedIds.length === selectableIds.length,
      someOnPageSelected: selectedIds.length > 0 && selectedIds.length < selectableIds.length,
      getRowLabel: (r) => `${r.supplier_code} ${r.supplier_item_code}`.trim(),
    })
    return { ...base, cell: (r) => (isSupplierCodeSelectable(r, can) ? base.cell(r) : <span />) }
  }, [selectableIds, selectedIds, raw, toggleRow, toggleAllOnPage, can])

  return { selectedIds, isSelectable: (r: ProductSupplierCode) => isSupplierCodeSelectable(r, can), isSelected: (id: number) => raw.has(id), toggle: toggleRow, clear, selectionColumn }
}
