import { Check } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { PageContainer } from '@/shared/ui/page-container'

interface LeaveDecidedNoticeProps {
  /** Câu từ `leaveDecidedOutcome`, ví dụ "Bạn đã duyệt đơn này". */
  text: string
  /** Đường về danh sách của loại chứng từ. */
  listPath: string
  listLabel: string
}

/**
 * Màn thay thế khi người duyệt vừa ký xong mà đọc lại bị chặn (CR-260): báo đã xử lý, không còn nút duyệt, kèm đường về Việc
 * cần làm và danh sách. Dùng chung cho đơn nghỉ phép, phiếu nghỉ bù, phiếu thanh toán nghỉ phép.
 */
export function LeaveDecidedNotice({ text, listPath, listLabel }: LeaveDecidedNoticeProps) {
  return (
    <PageContainer>
      <div role="status" className="mx-auto max-w-lg space-y-3 rounded-lg border bg-card p-6 text-center">
        <Check className="mx-auto size-8 text-emerald-600" />
        <p className="text-base font-semibold">{text}</p>
        <p className="text-sm text-muted-foreground">
          Đã chuyển sang bước sau. Bạn không còn việc với chứng từ này nên không xem tiếp được.
        </p>
        <div className="flex flex-wrap justify-center gap-2">
          <Button asChild>
            <Link to={`${appRoutes.me}?tab=tasks`}>Về Việc cần làm</Link>
          </Button>
          <Button asChild variant="outline">
            <Link to={listPath}>{listLabel}</Link>
          </Button>
        </div>
      </div>
    </PageContainer>
  )
}
