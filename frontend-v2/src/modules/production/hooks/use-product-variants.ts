import { useQuery } from '@tanstack/react-query'
import { useWatch, type Control } from 'react-hook-form'

import { queryKeys } from '@/shared/constants/query-keys'
import { useCrudSourceOptions, type CrudRecord } from '@/shared/crud'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { productBatchApi, type ProductBatchCheckResult } from '../api/product-batch-api'
import { ATTRIBUTE_DRAFT_FIELD, toAttributePatch, type AttributeDraftMap } from '../utils/product-attribute-draft'
import { buildVariantRows, MAX_VARIANT_ROWS, type VariantState } from '../utils/product-variants'
import { useAttributes, useAttributeUnits, useItemGroupRefs } from './use-attributes'

const BRAND_SOURCE = { url: '/api/product-brands' }
const keys = queryKeys.production

/** Bảng mã sẽ tạo của phần khai nhiều mã, cùng kết quả kiểm trùng từng dòng (duoc-CR-888). `state` null là đang tạo một mã. */
export function useProductVariants(control: Control<CrudRecord>, state: VariantState | null) {
  const itemGroup = String(useWatch({ control, name: 'item_group' }) ?? '')
  const itemRole = String(useWatch({ control, name: 'item_role' }) ?? '')
  const brandId = String(useWatch({ control, name: 'brand_id' }) ?? '')
  const hhCode = String(useWatch({ control, name: 'hh_code' }) ?? '')
  const shared = (useWatch({ control, name: ATTRIBUTE_DRAFT_FIELD }) ?? {}) as AttributeDraftMap
  const isOn = state !== null

  const { data: attributes = [] } = useAttributes({ is_active: true })
  const { data: units = [] } = useAttributeUnits()
  const { data: brands = [] } = useCrudSourceOptions(BRAND_SOURCE)
  const { data: groups = [] } = useItemGroupRefs(itemGroup !== '')
  const groupId = groups.find((g) => g.name === itemGroup)?.id ?? 0
  const { data: groupSet = [] } = useAttributes({ is_active: true, item_group_id: groupId }, isOn && groupId > 0)
  //  Xin đủ trần một lần: thêm bớt giá trị không phải hỏi lại, mã gợi ý không nhảy.
  const { data: codes = [] } = useQuery({
    queryKey: keys.productCodeRun(itemGroup, itemRole),
    queryFn: () => productBatchApi.suggestCodes({ itemGroup, itemRole, count: MAX_VARIANT_ROWS }),
    enabled: isOn && Boolean(itemGroup || itemRole),
  })

  const brandName = brands.find((b) => String(b.value) === brandId)?.label
  const rows = state ? buildVariantRows(state, { attributes, units, itemGroup, brandName, shared, codes }) : []

  const body = JSON.stringify({
    item_group: itemGroup, brand_id: Number(brandId) || null, hh_code: hhCode,
    rows: rows.map((row) => ({ code: row.code, items: toAttributePatch(row.drafts).filter((item) => !item.clear) })),
  })
  const checkedBody = useDebouncedValue(body)
  const check = useQuery({ queryKey: keys.productBatchCheck(checkedBody), queryFn: () => productBatchApi.check(JSON.parse(checkedBody)), enabled: isOn && rows.length > 0, retry: false })
  //  Kết quả khớp theo THỨ TỰ dòng, nên bảng vừa đổi mà chưa kiểm lại thì bỏ, kẻo câu báo nằm nhầm dòng.
  const checks: ProductBatchCheckResult[] = checkedBody === body ? (check.data ?? []) : []

  return { attributes, units, groupSet, shared, rows, checks }
}
