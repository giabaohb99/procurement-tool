import { Check } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { PageContainer } from '@/shared/ui/page-container'

import type { LeaveDecidedOutcome } from '../utils/leave-decided-outcome'

interface LeaveDecidedNoticeProps {
  /** Kết quả `leaveDecidedOutcome`: câu chính và dòng phụ theo quyết định. */
  outcome: LeaveDecidedOutcome
  /** Đường về danh sách của loại chứng từ. */
  listPath: string
  listLabel: string
}

/**
 * Màn thay thế khi người duyệt vừa ký xong mà đọc lại bị chặn (CR-260): báo đã xử lý, không còn nút duyệt, kèm đường về Việc
 * cần làm và danh sách. Dùng chung cho đơn nghỉ phép, phiếu nghỉ bù, phiếu thanh toán nghỉ phép.
 */
export function LeaveDecidedNotice({ outcome, listPath, listLabel }: LeaveDecidedNoticeProps) {
  return (
    <PageContainer>
      <div role="status" className="mx-auto max-w-lg space-y-3 rounded-lg border bg-card p-6 text-center">
        <Check className="mx-auto size-8 text-emerald-600" />
        <p className="text-base font-semibold">{outcome.title}</p>
        <p className="text-sm text-muted-foreground">
          {outcome.detail}. Bạn không còn việc với chứng từ này nên không xem tiếp được.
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
