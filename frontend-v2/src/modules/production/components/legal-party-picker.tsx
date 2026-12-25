import { useMemo, useState } from 'react'

import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { useLegalProcessorOptions, useLegalRefOptions } from '../hooks/use-legal-ref-options'
import { MAX_PARTY_TEXT, readPartyValue, writePartyValue, type PartyRow } from '../utils/legal-party-row'

interface LegalPartyPickerProps {
  row: PartyRow
  onChange: (patch: Partial<PartyRow>) => void
  ariaLabel: string
}

/**
 * MỘT ô ghi *Công ty, đơn vị* (duoc-CR-912), thay cho ba ô tên gõ tay, công ty, nơi gia công. Danh sách chia hai nhóm: công ty của mình (nạp đủ)
 * và nơi gia công (tra tại máy chủ khi gõ). Không có trong danh sách thì ghi luôn chữ vừa gõ. Thiếu quyền xem công ty thì nhóm đó không hiện.
 */
export function LegalPartyPicker({ row, onChange, ariaLabel }: LegalPartyPickerProps) {
  const [keyword, setKeyword] = useState('')
  const { companyOptions } = useLegalRefOptions(true)
  const processors = useLegalProcessorOptions(keyword, true)
  const value = readPartyValue(row)

  const options = useMemo<SearchSelectOption[]>(() => {
    const list: SearchSelectOption[] = [
      ...companyOptions.map((o) => ({ ...o, value: `company:${o.value}`, group: 'Công ty của mình', groupTone: 'sky' as const })),
      ...processors.options.map((o) => ({ ...o, value: `supplier:${o.value}`, group: 'Nơi gia công', groupTone: 'emerald' as const })),
    ]
    if (!value || list.some((o) => o.value === value)) return list
    const name = row.party_name.trim()
    const isTyped = value.startsWith('text:')
    return [{ value, label: name || row.label, hint: isTyped ? 'Tên gõ tay' : undefined, group: 'Đang ghi', groupTone: 'slate' }, ...list]
  }, [companyOptions, processors.options, value, row.party_name, row.label])

  return (
    <SearchSelect
      value={value}
      options={options}
      onChange={(next) => next !== value && onChange(writePartyValue(next, options.find((o) => o.value === next)?.label ?? ''))}
      onSearchChange={setKeyword}
      onCreate={(name) => onChange(writePartyValue(`text:${name}`, ''))}
      createLabels={{ use: 'Ghi tên', idle: 'Gõ tên khác, không có trong danh sách', input: 'Tên công ty, đơn vị', maxLength: MAX_PARTY_TEXT }}
      clearable
      wrap
      size="sm"
      ariaLabel={ariaLabel}
      placeholder="Chọn hoặc gõ tên"
      searchPlaceholder="Gõ tên hoặc mã để tìm…"
      emptyMessage="Không có trong danh sách"
    />
  )
}
