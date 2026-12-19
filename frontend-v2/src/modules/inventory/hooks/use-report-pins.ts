import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { apiPut } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { fetchMyPreferences, type UserPreferences } from '@/shared/theme/theme-api'
import {
  parseReportPins,
  REPORT_PINS_PREF_KEY,
  serializeReportPins,
  toggleReportPin,
} from '../utils/stock-report-picker'

/**
 * Báo cáo kho đã ghim của người đang đăng nhập (plan 261219 Q2: lưu theo tài khoản). Cùng khóa đệm `auth.preferences` với
 * các tùy chọn khác; ghim lạc quan, lỗi thì quay về bản cũ; bấm liên tiếp thì gửi nối đuôi (cùng cách `usePinnedLists`).
 */
export function useReportPins() {
  const queryClient = useQueryClient()
  const key = queryKeys.auth.preferences()
  const { data } = useQuery({ queryKey: key, queryFn: fetchMyPreferences, staleTime: 60_000 })
  const pins = parseReportPins(data?.[REPORT_PINS_PREF_KEY])

  const save = useMutation({
    scope: { id: 'inventory-report-pins' },
    mutationFn: (codes: string[]) =>
      apiPut<UserPreferences>('/api/me/preferences', { values: { [REPORT_PINS_PREF_KEY]: serializeReportPins(codes) } }),
    onMutate: async (codes) => {
      await queryClient.cancelQueries({ queryKey: key })
      const previous = queryClient.getQueryData<UserPreferences>(key)
      queryClient.setQueryData<UserPreferences>(key, { ...(previous ?? {}), [REPORT_PINS_PREF_KEY]: serializeReportPins(codes) })
      return { previous }
    },
    onError: (_error, _codes, context) => {
      if (context?.previous) queryClient.setQueryData(key, context.previous)
    },
    onSuccess: (prefs) => queryClient.setQueryData(key, prefs),
  })

  return { pins, toggle: (code: string) => save.mutate(toggleReportPin(pins, code)) }
}
