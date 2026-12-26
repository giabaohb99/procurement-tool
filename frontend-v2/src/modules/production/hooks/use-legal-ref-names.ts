import { useLegalProcessorOptions, useLegalRefOptions } from './use-legal-ref-options'

export type LegalFilterKind = 'brand' | 'company' | 'supplier'

/** Hàm tra tên thương hiệu, công ty, nơi gia công theo id cho nhãn bộ lọc; chưa tra được thì `#id`. */
export function useLegalRefNames() {
  const { brandOptions, companyOptions } = useLegalRefOptions(true)
  const { options: processorOptions } = useLegalProcessorOptions('', true)
  const lists = { brand: brandOptions, company: companyOptions, supplier: processorOptions }
  return (kind: LegalFilterKind, id: number) => lists[kind].find((o) => o.value === String(id))?.label ?? `#${id}`
}
