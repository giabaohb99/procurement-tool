import { useMutation } from '@tanstack/react-query'

import { bomApi } from '../api/bom-api'
import type { BomExplodeRequest } from '../types/bom'

/**
 * Bung định mức thành vật tư từng tầng. Cố ý là `useMutation`, KHÔNG `useQuery`: đường bung ghi nhật ký xem công thức,
 * nên chỉ gọi khi người dùng bấm, không gọi lúc mở màn (bẫy *gọi API tốn lúc mở màn*). Không ghi dữ liệu nên không làm mới gì.
 */
export function useBomExplode() {
  return useMutation({
    mutationFn: (v: { id: number; body: BomExplodeRequest }) => bomApi.explode(v.id, v.body),
  })
}
