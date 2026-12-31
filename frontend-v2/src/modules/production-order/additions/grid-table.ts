/**
 * Kiểu bảng có dòng xen kẽ nền nhạt và vạch chia cột, lấy đúng màu của bảng danh sách ERP (`shared/data-table`). Đặt vào
 * `containerClassName`; ô của bảng con bên trong không bị ảnh hưởng vì chỉ chọn theo cấp con trực tiếp.
 */
export const GRID_TABLE =
  'rounded-lg border [&>table>thead>tr>th]:h-10 [&>table>thead>tr>th]:px-2.5 [&>table>thead>tr>th]:font-bold [&>table>thead>tr>th]:text-row-head-foreground [&>table>thead>tr>th]:border-r [&>table>thead>tr>th:last-child]:border-r-0 [&>table>tbody>tr>td]:border-r [&>table>tbody>tr>td:last-child]:border-r-0'
/** Nền của dòng thứ `index` (đếm từ 0): dùng chỉ số thay cho `even:` vì bảng có dòng mở ra chen giữa. */
export const stripe = (index: number) => (index % 2 ? 'bg-row-stripe hover:bg-row-hover' : 'bg-card hover:bg-row-hover')
