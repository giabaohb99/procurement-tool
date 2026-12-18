import { CrudDetailPage, resolveFormFields, type CrudFormField } from '@/shared/crud'
import { CONTRACT_CRUD_CONFIG } from '../config/contract-crud'

// Chỉ đổi thứ tự và lời dẫn khi tạo. Giữ nguyên nguồn dữ liệu, điều kiện gia hạn và giá trị mặc định.
const layout: Record<
  string,
  Pick<CrudFormField, 'section' | 'hint' | 'placeholder'> & { label?: string }
> = {
  title: {
    section: 'Thông tin hợp đồng',
    label: 'Tên hợp đồng',
    placeholder: 'VD: Hợp đồng cung ứng bao bì',
  },
  code: {
    section: 'Thông tin hợp đồng',
    label: 'Số hợp đồng',
    placeholder: 'Để trống để tự sinh mã',
    hint: 'Không thể đổi số sau khi tạo.',
  },
  contract_type: { section: 'Thông tin hợp đồng' },
  status: { section: 'Thông tin hợp đồng' },
  company_id: { section: 'Các bên ký kết', label: 'Công ty ký hợp đồng', hint: undefined },
  party_type: { section: 'Các bên ký kết', label: 'Loại đối tác' },
  party_code: {
    section: 'Các bên ký kết',
    label: 'Mã đối tác',
    hint: 'Với nhà cung cấp, nhập đúng tên viết tắt để liên kết hợp đồng.',
  },
  party_name: { section: 'Các bên ký kết', hint: 'Tự điền nếu tìm thấy mã nhà cung cấp.' },
  start_date: { section: 'Thời hạn và ký kết', label: 'Ngày ký / bắt đầu' },
  end_date: { section: 'Thời hạn và ký kết' },
  is_processing: { section: 'Thời hạn và ký kết' },
  renewal_note: { section: 'Thời hạn và ký kết' },
  signed: { section: 'Thời hạn và ký kết' },
  is_renewing: { section: 'Thời hạn và ký kết' },
  note: { label: 'Ghi chú và điều khoản phụ', placeholder: 'Nhập điều khoản bổ sung nếu có' },
}

const order = new Map(Object.keys(layout).map((name, index) => [name, index]))
const createConfig = {
  ...CONTRACT_CRUD_CONFIG,
  detailMaxWidth: 'max-w-none',
  divideFormSections: true,
  description: 'Các trường có dấu * là bắt buộc.',
  formFields: resolveFormFields(CONTRACT_CRUD_CONFIG.formFields, {})
    .map((field) => ({ ...field, ...layout[field.name] }))
    .sort((a, b) => (order.get(a.name) ?? order.size) - (order.get(b.name) ?? order.size)),
}

export function ContractCreatePage() {
  return <CrudDetailPage config={createConfig} />
}
