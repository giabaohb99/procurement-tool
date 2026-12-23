/** Loại hình và ngành nghề chung ở đầu tên công ty: bỏ đi còn phần tên riêng, thứ người đọc nhận ra. Cụm dài đứng trước cụm ngắn. */
const GENERIC_PREFIX =
  /^(?:công ty|cty|trách nhiệm hữu hạn|tnhh|cổ phần|cp|một thành viên|mtv|sản xuất|thương mại|dịch vụ|xuất nhập khẩu|đầu tư|tmdv|sxtm|xnk|sx|tm|dv|và)[\s\-,.&]+/i

/** *CÔNG TY TNHH BAO BÌ HNS* thành *BAO BÌ HNS*. Tên chỉ gồm chữ chung thì giữ phần còn lại cuối cùng, không trả rỗng. */
export function shortenCompanyName(name: string): string {
  let rest = name.normalize('NFC').trim()
  while (GENERIC_PREFIX.test(rest)) rest = rest.replace(GENERIC_PREFIX, '')
  return rest
}
