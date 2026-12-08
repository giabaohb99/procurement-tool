/**
 * Dạng so khớp của một địa chỉ IP: bỏ khoảng trắng, chữ thường (IPv6), bỏ tiền tố IPv4-ánh-xạ `::ffff:`. Dùng để đối
 * chiếu IP đã thấy của một người với danh sách chặn — máy chủ chuẩn hóa IP lúc chặn nên hai phía có thể khác cách viết.
 */
export function normalizeVpnIp(ip: string | null | undefined): string {
  const text = (ip ?? '').trim().toLowerCase()
  return /^::ffff:\d{1,3}(\.\d{1,3}){3}$/.test(text) ? text.slice(7) : text
}
