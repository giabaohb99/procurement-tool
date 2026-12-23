import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'

import { APPROVAL_ALL as ALL, MY_APPROVAL_OPTIONS } from '../hooks/use-approval-list-filters'

/** bao-CR-821 — hai ô lọc theo người duyệt; luật loại trừ nhau ở `useApprovalListFilters`. */

interface EmployeeOption {
  id: number
  code?: string | null
  full_name: string
}

export function MyApprovalSelect({
  value,
  onChange,
}: {
  value: string
  onChange: (next: string) => void
}) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger className="h-9 w-full text-xs md:w-36" aria-label="Lọc theo duyệt của tôi">
        <SelectValue placeholder="Duyệt của tôi" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Duyệt của tôi: tất cả</SelectItem>
        {MY_APPROVAL_OPTIONS.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

export function ApproverFilterSelect({
  value,
  onChange,
  employees,
}: {
  value: string
  onChange: (next: string) => void
  employees: EmployeeOption[]
}) {
  //  Không bật `clearable`: nút xóa trả chuỗi rỗng, `Number('')` = 0 là id THẬT (bẫy duoc-CR-322).
  return (
    <SearchSelect
      value={value}
      onChange={onChange}
      options={[
        { value: ALL, label: 'Tất cả trưởng phòng phê duyệt' },
        ...employees.map((employee) => ({
          value: String(employee.id),
          label: employee.code ? `${employee.full_name} (${employee.code})` : employee.full_name,
        })),
      ]}
      placeholder="Trưởng phòng phê duyệt"
      searchPlaceholder="Tìm tên hoặc mã nhân sự…"
      emptyMessage="Không tìm thấy nhân sự nào."
      ariaLabel="Lọc theo trưởng phòng phê duyệt"
      className="h-9 w-full text-xs md:w-36"
    />
  )
}
