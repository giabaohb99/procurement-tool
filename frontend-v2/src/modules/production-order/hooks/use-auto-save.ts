import { useEffect, useRef, useState, useSyncExternalStore } from 'react'

import { extractErrorMessage } from '@/core/api/response-envelope'
import { readFieldErrors } from '../utils/order-line-draft'

export const NOT_CONNECTED = 'Chưa lưu được vì mất kết nối. Bấm Thử lại.'

export interface AutoSave<T> {
  /** Lượt lưu gần nhất bị hỏng: giá trị người dùng vừa nhập và câu báo. `null` là không có gì chờ lưu. */
  failed: { value: T; text: string } | null
  save: (value: T) => void
  retry: () => void
  /** Người dùng đã đổi về giá trị máy chủ đang giữ: không còn gì để lưu. */
  clear: () => void
}

//  Các ô đang chưa lưu được trên trang, để rời trang thì hỏi.
const unsaved = new Set<object>()
const listeners = new Set<() => void>()
const notify = () => listeners.forEach((listener) => listener())

/** Trang còn ô tự lưu nào chưa lưu được không. */
export function useHasFailedAutoSave(): boolean {
  return useSyncExternalStore(
    (listener) => {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    () => unsaved.size > 0,
  )
}

/**
 * Một chỗ dùng chung cho MỌI ô tự lưu của Đơn hàng sản xuất (A1 chốt 29/12). Lưu hỏng thì ô giữ giá trị vừa nhập, nhãn
 * *Tự lưu* đổi thành *Chưa lưu được* kèm *Thử lại* (`AutoSaveMark`) và đứng yên tới khi lưu được hoặc người dùng đổi về giá
 * trị cũ. Máy chủ từ chối thì hiện đúng câu của máy chủ; `field` là tên ô để lấy câu lỗi riêng của ô đó.
 */
export function useAutoSave<T>(send: (value: T) => Promise<unknown>, field = ''): AutoSave<T> {
  const [failed, setFailed] = useState<AutoSave<T>['failed']>(null)
  //  Hai lượt lưu chồng nhau thì chỉ kết quả của lượt sau cùng được tính.
  const turn = useRef(0)

  const isFailed = failed !== null
  useEffect(() => {
    if (!isFailed) return
    const token = {}
    unsaved.add(token)
    notify()
    return () => {
      unsaved.delete(token)
      notify()
    }
  }, [isFailed])

  const save = (value: T) => {
    const mine = ++turn.current
    void send(value).then(
      () => mine === turn.current && setFailed(null),
      (error: unknown) => mine === turn.current && setFailed({ value, text: failText(error, field) }),
    )
  }
  return {
    failed,
    save,
    retry: () => failed && save(failed.value),
    clear: () => {
      turn.current += 1
      setFailed(null)
    },
  }
}

function failText(error: unknown, field: string): string {
  if (!(error as { response?: unknown } | null)?.response) return NOT_CONNECTED
  return readFieldErrors(error).find((item) => item.field === field)?.message || extractErrorMessage(error)
}
