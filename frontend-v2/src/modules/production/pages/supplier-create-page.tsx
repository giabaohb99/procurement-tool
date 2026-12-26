import { CrudDetailPage, resolveFormFields, type CrudFormField } from '@/shared/crud'
import { SUPPLIER_CRUD_CONFIG } from '../config/supplier-crud'

// Chỉ thay cách trình bày khi tạo, giữ nguyên quy tắc nhập và dữ liệu mặc định của trang chi tiết.
const presentation: Record<string, Pick<CrudFormField, 'section' | 'hint'>> = {
  name: { section: 'Thông tin pháp lý' },
  code: {
    section: 'Thông tin pháp lý',
    hint: 'Tên viết tắt phải duy nhất và không thể đổi sau khi tạo.',
  },
  supplier_type: { section: 'Thông tin pháp lý' },
  legal_type: { section: 'Thông tin pháp lý' },
  tax_code: { section: 'Thông tin pháp lý' },
  contact_person: { section: 'Liên hệ' },
  phone: { section: 'Liên hệ' },
  address: { section: 'Liên hệ' },
  payment_terms: { section: 'Thanh toán và hóa đơn' },
  vat: {
    section: 'Thanh toán và hóa đơn',
    hint: 'Nhập từ 0 đến dưới 100%. Áp dụng cho đơn mua hàng mới.',
  },
  invoice_deadline: {
    section: 'Thanh toán và hóa đơn',
    hint: 'Để trống nếu nhận hóa đơn chậm nhất 24 giờ sau khi nhận hàng.',
  },
  bank_name: { section: 'Tài khoản ngân hàng' },
  bank_account: { section: 'Tài khoản ngân hàng' },
  bank_account_name: { section: 'Tài khoản ngân hàng' },
  inspection_days: {
    section: 'Kiểm tra và đổi trả',
    hint: 'Nhập 0 để dùng thời hạn mặc định 15 ngày.',
  },
  return_days: { section: 'Kiểm tra và đổi trả', hint: 'Nhập 0 để dùng thời hạn mặc định 7 ngày.' },
  is_active: {
    section: 'Thiết lập giao dịch',
    hint: 'Cho phép chọn nhà cung cấp khi lập chứng từ mới.',
  },
  is_processor: {
    section: 'Thiết lập giao dịch',
    hint: 'Theo dõi hạn hợp đồng và giấy phép gia công.',
  },
  is_internal: {
    section: 'Thiết lập giao dịch',
    hint: 'Nhà máy của công ty mình; ẩn khỏi ô chọn khi lập đơn mua và yêu cầu thanh toán.',
  },
}

// Thứ tự khai báo cũng là thứ tự nhập bằng phím Tab. Ô mới chưa xếp nhóm vẫn hiện cuối trang.
const fieldOrder = new Map(Object.keys(presentation).map((name, index) => [name, index]))

const createConfig = {
  ...SUPPLIER_CRUD_CONFIG,
  divideFormSections: true,
  description: 'Các trường có dấu * là bắt buộc.',
  formFields: resolveFormFields(SUPPLIER_CRUD_CONFIG.formFields, {})
    .map((field) => ({
      ...field,
      ...presentation[field.name],
      fitColumn: true,
    }))
    .sort(
      (a, b) =>
        (fieldOrder.get(a.name) ?? fieldOrder.size) - (fieldOrder.get(b.name) ?? fieldOrder.size),
    ),
}

export function SupplierCreatePage() {
  return <CrudDetailPage config={createConfig} />
}
