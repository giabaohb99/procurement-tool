import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'

/** Chạy một lần ghi; hỏng thì báo lỗi bằng toast. Trả `true` khi ghi được. */
export async function toastOnError(task: () => Promise<unknown>): Promise<boolean> {
  try {
    await task()
    return true
  } catch (error) {
    toast.error(extractErrorMessage(error))
    return false
  }
}
