import type { AxiosError } from 'axios'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'

interface RequestLoadErrorProps {
  error: unknown
  onRetry: () => void
}

/**
 * Không mở được yêu cầu. Máy chủ lỗi hay mất mạng thì mời thử lại; chỉ khi máy chủ nói không có (hoặc mã trên đường
 * dẫn sai) mới báo không tìm thấy, kẻo người dùng tưởng yêu cầu đã bị xóa.
 */
export function RequestLoadError({ error, onRetry }: RequestLoadErrorProps) {
  const navigate = useNavigate()
  const status = (error as AxiosError | null)?.response?.status
  if (error && !(status && status >= 400 && status < 500)) {
    return (
      <ErrorState title="Không tải được yêu cầu sản xuất" description="Máy chủ chưa trả lời. Đợi một chút rồi thử lại.">
        <Button variant="outline" onClick={onRetry}>
          Thử lại
        </Button>
      </ErrorState>
    )
  }
  return (
    <ErrorState
      title="Không tìm thấy yêu cầu sản xuất"
      description="Yêu cầu có thể đã bị xóa hoặc nằm ngoài phạm vi dữ liệu của bạn."
    >
      <Button variant="outline" onClick={() => navigate(appRoutes.production.requests)}>
        Về danh sách yêu cầu
      </Button>
    </ErrorState>
  )
}
