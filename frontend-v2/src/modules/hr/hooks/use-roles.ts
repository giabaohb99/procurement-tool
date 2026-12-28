import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import { roleApi } from '../api/role-api'
import type { RolePermissionRow } from '../types/role'

/**
 * Danh sách vai trò — backend trả mảng thô, không phân trang.
 *
 * `enabled`: backend gác `role.read`; trang mượn danh sách chỉ để chọn (vd Cài đặt nhân sự) phải tự tắt khi thiếu
 * quyền, kẻo người dùng ăn toast 403 ngay lúc mở trang.
 */
export function useRoles(options: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.hr.roles(),
    queryFn: () => roleApi.list(),
    enabled: options.enabled ?? true,
  })
}

/**
 * Entity / action / scope để dựng ma trận. Gần như bất biến trong một phiên
 * làm việc nên để `staleTime` dài, tránh gọi lại mỗi lần đổi tab.
 *
 * `enabled`: backend chặn `role.read`. Hộp thoại Phạm vi mượn meta này chỉ để
 * đọc NHÃN của bậc, nên thiếu quyền thì phải tự tắt — 403 trên GET không bật
 * toast, người dùng chỉ thấy một khung trống không lời giải thích.
 */
export function usePermissionMeta(options: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.hr.permissionMeta(),
    queryFn: () => roleApi.meta(),
    staleTime: 30 * 60 * 1000,
    enabled: options.enabled ?? true,
  })
}

/** Ma trận quyền hiện tại của một vai trò. Xem ghi chú `enabled` ở `usePermissionMeta`. */
export function useRolePermissions(roleId: number, options: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.hr.rolePermissions(roleId),
    queryFn: () => roleApi.getPermissions(roleId),
    enabled: roleId > 0 && (options.enabled ?? true),
  })
}

export function useCreateRole() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (payload: { code: string; name: string; description?: string; source_limit?: string }) =>
      roleApi.create(payload),
    onSuccess: () => {
      toast.success('Đã tạo vai trò')
      void queryClient.invalidateQueries({ queryKey: queryKeys.hr.roles() })
    },
  })
}

/** Đổi tên / mô tả / phạm vi công nợ của một vai trò. Không đụng tới ma trận quyền. */
export function useUpdateRole() {
  const queryClient = useQueryClient()

  return useMutation({
    //  Chỉ gửi ô có đổi: máy chủ sửa theo ô được gửi (`exclude_unset`), ô vắng giữ nguyên — đổi tên không làm mất cờ
    //  `source_limit` (plan Sản xuất điều 55).
    mutationFn: ({
      roleId,
      name,
      description,
      source_limit,
    }: {
      roleId: number
      name?: string
      description?: string
      source_limit?: string
    }) => roleApi.update(roleId, { name, description, source_limit }),
    onSuccess: () => {
      toast.success('Đã cập nhật vai trò')
      void queryClient.invalidateQueries({ queryKey: queryKeys.hr.roles() })
    },
  })
}

/**
 * Lưu thứ tự vai trò sau khi kéo thả.
 *
 * KHÔNG toast lúc thành công: mỗi lần thả một dòng là một lần gọi, mà người ta
 * hay kéo liên tiếp mấy dòng — bắn toast mỗi lần thì màn hình đầy bóng thông báo
 * trong khi bản thân danh sách đã tự nói kết quả rồi. Lỗi thì vẫn phải báo, vì
 * lúc đó thứ nhìn thấy (đã đổi chỗ) khác thứ đã lưu.
 */
export function useSaveRoleOrder() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (roleIds: number[]) => roleApi.saveOrder(roleIds),
    onError: () => toast.error('Không lưu được thứ tự vai trò — tải lại trang để xem thứ tự thật.'),
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.hr.roles() }),
  })
}

export function useDeleteRole() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (roleId: number) => roleApi.remove(roleId),
    onSuccess: () => {
      toast.success('Đã xóa vai trò')
      void queryClient.invalidateQueries({ queryKey: queryKeys.hr.all })
    },
  })
}

/**
 * Lưu cả ma trận quyền của vai trò.
 *
 * ⚠️ Backend cache hồ sơ phân quyền 60 giây trong tiến trình
 * (`_PERM_CACHE`) — người đang đăng nhập có thể phải chờ tới một phút mới thấy
 * quyền mới. Đây là hành vi của server, không phải cache của react-query.
 */
export function useSaveRolePermissions() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ roleId, rows }: { roleId: number; rows: RolePermissionRow[] }) =>
      roleApi.setPermissions(roleId, rows),
    onSuccess: (_data, variables) => {
      toast.success('Đã lưu phân quyền')
      void queryClient.invalidateQueries({
        queryKey: queryKeys.hr.rolePermissions(variables.roleId),
      })
    },
  })
}
