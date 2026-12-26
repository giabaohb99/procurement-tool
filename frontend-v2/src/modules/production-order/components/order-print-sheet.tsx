import type { OrderPrintPreview } from '../types/production-order'

/** Khóa đã đưa lên dòng Số · Ngày và Kính gửi thì không lặp ở danh sách dưới. */
const SHOWN_KEYS = new Set(['so_don', 'ngay_gui', 'ngay_don', 'noi_gia_cong'])

export function headerValue(data: OrderPrintPreview, key: string): string {
  return data.header.find((item) => item.key === key)?.value ?? ''
}

/**
 * Bề rộng gợi ý của vài cột (bảng tự co giãn, ô đầu bảng có width là bề rộng tối thiểu). Tên sản phẩm, tên pháp lý cần
 * rộng, không thì mỗi dòng cao bốn hàng chữ, tốn trang khi in; năm cột VTBB co lại. Cột khác để trình duyệt tự chia.
 */
function columnWidth(key: string): string | undefined {
  if (key === 'ten_san_pham') return '30mm'
  if (key === 'ten_phap_ly') return '24mm'
  if (key.startsWith('vtbb_')) return '16mm'
  return undefined
}

function otherHeader(data: OrderPrintPreview) {
  return data.header.filter((item) => !SHOWN_KEYS.has(item.key) && item.value)
}

/**
 * Tờ đơn đặt hàng gia công (M11): dùng chung cho hộp xem trước và trang in riêng. Chỉ hiện đúng chuỗi máy chủ trả
 * (`print-preview`), không tự tính. Đầu bảng nằm trong `thead` để trình duyệt lặp lại ở mỗi trang khi in.
 */
export function OrderPrintSheet({ data, orderCode }: { data: OrderPrintPreview; orderCode: string }) {
  const others = otherHeader(data)
  return (
    <div className="space-y-3 text-sm" data-testid="order-print-sheet">
      {data.banner && (
        <p className="rounded-md border border-amber-400 bg-amber-50 py-1 text-center font-semibold text-amber-900">
          {data.banner}
        </p>
      )}
      {/*  Đầu tờ như bản mẫu: tiêu đề, Số · Ngày, Kính gửi; các khóa đầu đơn còn lại máy chủ trả thì liệt kê dưới. */}
      <h2 className="text-center text-base font-bold uppercase">Đơn đặt hàng gia công</h2>
      <p className="text-center text-muted-foreground">
        Số: {headerValue(data, 'so_don') || orderCode}
        {(headerValue(data, 'ngay_gui') || headerValue(data, 'ngay_don')) &&
          ` · Ngày: ${headerValue(data, 'ngay_gui') || headerValue(data, 'ngay_don')}`}
      </p>
      {headerValue(data, 'noi_gia_cong') && (
        <p>
          Kính gửi: <span className="font-semibold">{headerValue(data, 'noi_gia_cong')}</span>
        </p>
      )}
      {others.length > 0 && (
        <dl className="grid gap-x-6 gap-y-1 sm:grid-cols-2 print:grid-cols-2">
          {others.map((item) => (
            <div key={item.key} className="flex gap-2">
              <dt className="text-muted-foreground">{item.label}:</dt>
              <dd className="font-medium">{item.value}</dd>
            </div>
          ))}
        </dl>
      )}
      <div className="overflow-x-auto print:overflow-visible">
        <table className="w-full border-collapse text-xs">
          <thead>
            <tr>
              {data.columns.map((column) => (
                <th
                  key={column.key}
                  data-col={column.key}
                  style={{ width: columnWidth(column.key) }}
                  className="border px-2 py-1 text-left font-semibold"
                >
                  {column.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.rows.map((row, index) => (
              <tr key={index}>
                {data.columns.map((column) => (
                  <td key={column.key} data-col={column.key} className="border px-2 py-1 align-top whitespace-pre-line">
                    {row[column.key] ?? ''}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr>
              <td colSpan={data.columns.length} className="border px-2 py-1 text-right font-semibold">
                Tổng: {data.totals.so_thung && `${data.totals.so_thung} thùng · `}
                {data.totals.so_thanh_pham} thành phẩm
              </td>
            </tr>
          </tfoot>
        </table>
      </div>
      <div className="grid grid-cols-2 gap-6 pt-6 text-center [break-inside:avoid] [break-before:avoid]">
        <div>
          Bên đặt hàng
          <p className="text-xs text-muted-foreground">(ký, ghi rõ họ tên)</p>
        </div>
        <div>
          Nơi gia công xác nhận
          <p className="text-xs text-muted-foreground">(ký, ghi rõ họ tên)</p>
        </div>
      </div>
    </div>
  )
}
