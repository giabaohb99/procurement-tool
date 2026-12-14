import { apiGet, apiPost, apiPut } from '@/core/api'

import type {
  Attribute,
  AttributeOption,
  AttributeValueInput,
  ProductAttributes,
  SuggestedCode,
  TypeAttribute,
  TypeAttributeInput,
} from '../types/item-master'

/** Gọi API danh mục mã hàng sản xuất: bộ thuộc tính của loại mã, giá trị chọn, thuộc tính của mã, gợi ý mã, kiểm trùng. */
export const itemMasterApi = {
  /** Mọi thuộc tính đang dùng, xếp theo thứ tự hiện (tối đa 500 — từ điển thuộc tính chỉ vài chục dòng). */
  listAttributes: () =>
    apiGet<{ total: number; items: Attribute[] }>('/api/attributes', {
      params: { page: 1, page_size: 500, is_active: true, sort_by: 'sort_order', sort_dir: 'asc' },
    }),
  /** Tạo nhanh một thuộc tính trong từ điển (quyền `item_group.create`) — từ hộp Thêm thuộc tính của trang sản phẩm. */
  createAttribute: (body: { code: string; name: string; data_type: number; unit_label: string }) =>
    apiPost<Attribute>('/api/attributes', body),
  getTypeAttributes: (typeId: number) =>
    apiGet<{ items: TypeAttribute[] }>(`/api/item-code-types/${typeId}/attributes`),
  putTypeAttributes: (typeId: number, items: TypeAttributeInput[]) =>
    apiPut<{ items: TypeAttribute[] }>(`/api/item-code-types/${typeId}/attributes`, { items }),

  getOptions: (attributeId: number) =>
    apiGet<{ items: AttributeOption[] }>(`/api/attributes/${attributeId}/options`),
  /** `id = 0` = giá trị mới. Giá trị đã có mã hàng dùng mà bị bỏ khỏi danh sách thì máy chủ chỉ chuyển sang ngưng dùng. */
  putOptions: (attributeId: number, options: AttributeOption[]) =>
    apiPut<{ items: AttributeOption[] }>(`/api/attributes/${attributeId}/options`, { options }),

  getProductAttributes: (productId: number) =>
    apiGet<ProductAttributes>(`/api/products/${productId}/attributes`),
  /** Thuộc tính còn thêm được vào trang của mã (đang dùng, chưa thuộc loại mã, mã chưa có giá trị). */
  getAddableAttributes: (productId: number) =>
    apiGet<{ items: TypeAttribute[] }>(`/api/products/${productId}/attributes/addable`),
  /** Mã còn trống không (so không phân biệt hoa thường); `excludeId` = mã hàng đang sửa. */
  checkCodeAvailable: (code: string, excludeId = 0) =>
    apiGet<{ code: string; available: boolean }>('/api/products/meta/code-available', {
      params: { code, exclude_id: excludeId },
    }),
  putProductAttributes: (productId: number, values: AttributeValueInput[]) =>
    apiPut<ProductAttributes>(`/api/products/${productId}/attributes`, { values }),

  suggestCode: (codeTypeId: number, hhCode: string) =>
    apiGet<SuggestedCode>('/api/products/meta/suggest-code', {
      params: { code_type_id: codeTypeId, hh_code: hhCode },
    }),
  /** Tìm mã hàng theo mã / tên ở máy chủ (danh mục hơn 6.800 mã — không nạp hết về ô chọn). */
  searchProducts: (keyword: string) =>
    apiGet<{ total: number; items: { code: string; name: string }[] }>('/api/products', {
      params: { search: keyword, page: 1, page_size: 30 },
    }),
  /** Chốt / bỏ chốt các dòng mã NCC gia công (quyền `supplier_item_map.approve`). */
  confirmMaps: (ids: number[]) =>
    apiPost<{ changed: number; ids: number[] }>('/api/supplier-item-maps/confirm', { ids }),
  unconfirmMaps: (ids: number[]) =>
    apiPost<{ changed: number; ids: number[] }>('/api/supplier-item-maps/unconfirm', { ids }),
  checkDuplicate: (codeTypeId: number, values: AttributeValueInput[], excludeProductId = 0) =>
    apiPost<{ duplicates: string[] }>('/api/products/meta/check-duplicate', {
      code_type_id: codeTypeId,
      values,
      exclude_product_id: excludeProductId,
    }),
}
