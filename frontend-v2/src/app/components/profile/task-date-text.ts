import { formatDate } from '@/shared/utils/format-date'

/**
 * Nghĩa của ô `date` khác nhau theo loại việc (`dashboard/controller.py`): việc chờ duyệt là HẠN xử lý, YCMH / khảo sát / ĐMH
 * là ngày lập, công nợ là hạn trả... Không ghi nhãn thì hạn xử lý dễ bị đọc nhầm thành ngày lập (Agent 4 soát dev 28/12).
 * Loại lạ thì không ghi nhãn, giữ như cũ.
 */
const DATE_LABEL: Record<string, string> = {
  sign: 'Hạn xử lý',
  pr: 'Ngày lập',
  sr: 'Ngày lập',
  po: 'Ngày lập',
  late: 'Dự kiến giao',
  payable: 'Hạn trả',
  contract: 'Hết hạn',
  labor_contract: 'Hết hạn',
}

/** Chữ ngày của một việc, kèm nhãn theo loại khi biết. */
export function taskDateText(type: string, date: string): string {
  const label = DATE_LABEL[type]
  return label ? `${label}: ${formatDate(date)}` : formatDate(date)
}
