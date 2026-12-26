import { z } from 'zod'

/** Cận trên (không gồm) của hệ số: DECIMAL(18,6) lớn nhất là 999999999999,999999 (số này không biểu diễn đúng bằng số thực, nên so `< 1e12`). */
export const SUPPLIER_CODE_FACTOR_LIMIT = 1e12

/**
 * Hộp thêm / sửa cặp mã nhà cung cấp. Trần chuỗi khớp `schema.py` của backend (mã 100, tên 255, ghi chú 500).
 * Hệ số: `null` hay 0 là CHƯA NHẬP (hợp lệ, backend tự tính); có nhập thì phải lớn hơn 0 và tối đa 6 số lẻ.
 * Nhà cung cấp, tình trạng hàng chỉ bắt buộc lúc thêm (hộp sửa không có hai ô này, `supplier_id` để chuỗi rỗng).
 * Mã bên họ bắt buộc (duoc-CR-914) nhưng cặp cũ đang trống vẫn sửa được ô khác, nên kiểm ở hộp thoại chứ không ở đây.
 * Không dùng `.default()` / `.coerce` (xem quy ước ở `supplier-schema.ts`).
 */
export const productSupplierCodeSchema = z.object({
  supplier_id: z.string(),
  stock_condition: z.string(),
  supplier_item_code: z.string().trim().max(100, 'Mã bên họ tối đa 100 ký tự'),
  supplier_item_name: z.string().trim().max(255, 'Tên bên họ tối đa 255 ký tự'),
  supplier_unit_id: z.number().nullable(),
  conversion_factor: z
    .number()
    .nullable()
    .refine((v) => v === null || v >= 0, 'Hệ số không âm')
    .refine((v) => v === null || v < SUPPLIER_CODE_FACTOR_LIMIT, 'Hệ số quá lớn')
    .refine((v) => v === null || Math.abs(v * 1e6 - Math.round(v * 1e6)) < 1e-6, 'Hệ số tối đa 6 số lẻ'),
  note: z.string().trim().max(500, 'Ghi chú tối đa 500 ký tự'),
})

export type ProductSupplierCodeFormValues = z.infer<typeof productSupplierCodeSchema>
