/**
 * Dựng mã (slug) cho thuộc tính tạo nhanh trên trang sản phẩm từ tên tiếng Việt: bỏ dấu, `đ` thành `d`, ký tự khác chữ số thành
 * gạch dưới, chữ thường, tối đa 50 ký tự — đúng luật máy chủ (`AttributeCreate.code`: chữ không dấu, số, gạch dưới).
 * Tên không còn ký tự nào hợp lệ thì trả chuỗi rỗng để nơi gọi chặn nút Tạo.
 */
export function buildAttributeCode(name: string): string {
  return name
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '')
    .slice(0, 50)
    .replace(/_+$/g, '')
}
