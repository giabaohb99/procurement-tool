import { useMemo } from 'react'

import { createSelectionColumn } from '@/shared/data-table'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import type { CrudConfig, CrudRecord } from './types'

/** Ô tick của danh sách danh mục (duoc-CR-909). Màn không khai `renderSelectionActions` thì trả đúng bộ cột cũ. */
export function useCrudSelection<T extends CrudRecord>(config: CrudConfig<T>, rows: T[] | undefined) {
  const { selectedIds, toggleRow, toggleAllOnPage, clear, replace } = useRowSelection()
  const { columns: baseColumns, renderSelectionActions, getItemName } = config
  const idKey = String(config.idKey ?? 'id')
  const enabled = Boolean(renderSelectionActions)

  const columns = useMemo(() => {
    if (!enabled) return baseColumns
    const pageIds = (rows ?? []).map((row) => Number(row[idKey]))
    const ticked = pageIds.filter((id) => selectedIds.has(id)).length
    const column = createSelectionColumn<T>({
      getRowId: (row) => Number(row[idKey]),
      selectedIds,
      onToggleRow: toggleRow,
      onToggleAllOnPage: () => toggleAllOnPage(pageIds),
      allOnPageSelected: ticked > 0 && ticked === pageIds.length,
      someOnPageSelected: ticked > 0 && ticked < pageIds.length,
      getRowLabel: getItemName,
    })
    //  Người đã lưu bố cục cột từ trước vẫn thấy ô tick ở bìa trái, không lạc xuống cuối bảng.
    return [{ ...column, width: 44, placeAtStartWhenNew: true }, ...baseColumns]
  }, [enabled, baseColumns, rows, idKey, selectedIds, toggleRow, toggleAllOnPage, getItemName])

  return { columns, selectedIds: useMemo(() => [...selectedIds], [selectedIds]), clear, replace }
}
