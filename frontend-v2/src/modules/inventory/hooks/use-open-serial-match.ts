import { useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'

import type { StockProductRef } from '../types/stock-matrix'
import { serialMatchTarget } from '../utils/serial-match'

/**
 * Màn Tồn kho, Kho tổng: chuỗi tìm là một số seri và bảng còn đúng một dòng thì mở chi tiết mã (plan 261223 bản 0.2).
 *
 * Chỉ mở cho chuỗi người dùng vừa gõ hay quét ở màn này: chuỗi có sẵn trên đường dẫn lúc mở màn (bấm Quay lại từ chi tiết mã,
 * mở link gửi) thì không tự nhảy, kẻo không quay lại được. `stale`: dữ liệu đang là trang cũ giữ chỗ, chưa phải của chuỗi mới.
 */
export function useOpenSerialMatch(
  q: string,
  result: { items?: StockProductRef[]; total?: number } | undefined,
  stale: boolean,
) {
  const navigate = useNavigate()
  const handled = useRef(q.trim())

  useEffect(() => {
    const key = q.trim()
    if (stale || !result || !key || handled.current === key) return
    handled.current = key
    const target = serialMatchTarget(result, key)
    if (target) navigate(target)
  }, [q, result, stale, navigate])
}
