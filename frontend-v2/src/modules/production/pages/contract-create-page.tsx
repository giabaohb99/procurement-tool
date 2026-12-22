import { CrudDetailPage, resolveFormFields, type CrudFormField } from '@/shared/crud'
import { CONTRACT_CRUD_CONFIG } from '../config/contract-crud'

// Chỉ đổi lời dẫn khi tạo. Thứ tự, nhóm ô, nguồn dữ liệu, điều kiện gia hạn và giá trị mặc định theo cấu hình chung (duoc-CR-870).
const wording: Record<string, Partial<Pick<CrudFormField, 'label' | 'hint' | 'placeholder' | 'fullWidth'>>> = {
  title: { fullWidth: false, label: 'Tên hợp đồng', placeholder: 'VD: Hợp đồng cung ứng bao bì' },
  code: { label: 'Số hợp đồng', placeholder: 'Để trống để tự sinh mã', hint: 'Không thể đổi số sau khi tạo.' },
  party_code: { hint: 'Với nhà cung cấp, nhập đúng tên viết tắt để liên kết hợp đồng.' },
  party_name: { hint: 'Tự điền nếu tìm thấy mã nhà cung cấp.' },
  note: { placeholder: 'Nhập điều khoản bổ sung nếu có' },
}

const createConfig = {
  ...CONTRACT_CRUD_CONFIG,
  description: 'Các trường có dấu * là bắt buộc.',
  formFields: resolveFormFields(CONTRACT_CRUD_CONFIG.formFields, {}).map((field) => ({ ...field, ...wording[field.name] })),
}

export function ContractCreatePage() {
  return <CrudDetailPage config={createConfig} />
}
