import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { CrudDetailPage, resolveFormFields, type CrudFormField } from '@/shared/crud'
import { toDateInputValue } from '@/shared/utils/format-date'
import { ContractTitleField } from '../components/contract-title-field'
import { CONTRACT_CRUD_CONFIG } from '../config/contract-crud'

// Chỉ đổi lời dẫn khi tạo. Thứ tự, nhóm ô, nguồn dữ liệu, điều kiện gia hạn và giá trị mặc định theo cấu hình chung (duoc-CR-870).
const wording: Record<string, Partial<Pick<CrudFormField, 'label' | 'hint' | 'placeholder' | 'fullWidth'>>> = {
  code: { label: 'Số hợp đồng', placeholder: 'Để trống để tự sinh mã', hint: 'Không thể đổi số sau khi tạo.' },
  party_code: { hint: 'Với nhà cung cấp, nhập đúng tên viết tắt để liên kết hợp đồng.' },
  party_name: { hint: 'Tự điền nếu tìm thấy mã nhà cung cấp.' },
  note: { placeholder: 'Nhập điều khoản bổ sung nếu có' },
}

const createConfig = {
  ...CONTRACT_CRUD_CONFIG,
  description: 'Các trường có dấu * là bắt buộc.',
  formFields: resolveFormFields(CONTRACT_CRUD_CONFIG.formFields, {}).map(
    (field): CrudFormField =>
      field.name === 'title'
        ? { name: 'title', label: 'Tên hợp đồng', section: field.section, type: 'custom', fitColumn: true, defaultValue: '', render: (ctx) => <ContractTitleField {...ctx} /> }
        : { ...field, ...wording[field.name] },
  ),
}

/**
 * Mở từ tab *Hợp đồng* của một nhà cung cấp thì đường dẫn kèm `supplier_id`, `party_code`, `party_name`, và `company_id`, `contract_type`
 * khi các hợp đồng cũ chỉ có một giá trị (duoc-CR-884): điền sẵn các ô đó (vẫn sửa được). Ngày ký mặc định hôm nay. Nút quay lại đưa về đúng tab đó thay vì danh sách hợp đồng.
 */
export function ContractCreatePage() {
  const [searchParams] = useSearchParams()
  const partyCode = searchParams.get('party_code') ?? ''
  const partyName = searchParams.get('party_name') ?? ''
  const supplierId = searchParams.get('supplier_id') ?? ''

  const companyId = Number(searchParams.get('company_id')) || 0
  const contractType = searchParams.get('contract_type') ?? ''

  const config = useMemo(() => {
    const prefill: Record<string, unknown> = {
      start_date: toDateInputValue(new Date()),
      ...(partyCode && { party_type: 'supplier', party_code: partyCode, party_name: partyName }),
      ...(companyId > 0 && { company_id: companyId }),
      ...(contractType && { contract_type: contractType }),
    }
    return {
      ...createConfig,
      ...(/^\d+$/.test(supplierId) && { listRoute: `${appRoutes.production.supplierDetail(supplierId)}?tab=contracts`, backLabel: 'Về nhà cung cấp' }),
      formFields: createConfig.formFields.map((field) => (field.name in prefill ? { ...field, defaultValue: prefill[field.name] } : field)),
    }
  }, [partyCode, partyName, supplierId, companyId, contractType])

  return <CrudDetailPage config={config} />
}
