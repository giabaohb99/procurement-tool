import { createContext, useContext, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { flushSync } from 'react-dom'

import { extractErrorMessage } from '@/core/api/response-envelope'
import { confirm } from '@/shared/ui/confirm-dialog'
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

/** Các ô tự lưu nằm trong một hộp thoại: ô nào đang chưa lưu được, lượt lưu nào chưa có kết quả. */
interface AutoSaveScope {
  failed: Set<object>
  pending: Set<Promise<unknown>>
}
export const AutoSaveScopeContext = createContext<AutoSaveScope | null>(null)

/** Chờ tối đa chừng này cho lượt lưu đang chạy có kết quả rồi mới hỏi, kẻo mạng treo là hộp không đóng được. */
const PENDING_WAIT_MS = 3000

/**
 * Cửa đóng của hộp thoại có ô tự lưu: đóng hộp là mất giá trị đang chờ trong ô nên phải hỏi trước, như lúc rời trang. Bọc
 * nội dung hộp bằng `AutoSaveScopeContext` với `scope`, rồi cho MỌI cách đóng (nút Đóng, dấu x, Esc, bấm ra ngoài) đi qua
 * `guard`. Ô tự lưu ngoài hộp không tính.
 */
export function useAutoSaveGuard() {
  const [scope] = useState<AutoSaveScope>(() => ({ failed: new Set(), pending: new Set() }))
  const busy = useRef(false)

  const ask = async (proceed: () => void) => {
    if (busy.current) return
    busy.current = true
    try {
      if (scope.pending.size > 0) {
        await Promise.race([Promise.allSettled(scope.pending), new Promise((done) => setTimeout(done, PENDING_WAIT_MS))])
      }
      const lost = scope.failed.size > 0 || scope.pending.size > 0
      if (!lost || (await confirm(CLOSE_QUESTION))) proceed()
    } finally {
      busy.current = false
    }
  }
  const guard = (proceed: () => void) => {
    //  Ô chữ, ô ngày chỉ lưu khi rời ô: Esc giữa lúc gõ thì cho ô lưu trước rồi mới xét.
    flushSync(() => {
      if (document.activeElement instanceof HTMLElement) document.activeElement.blur()
    })
    if (scope.failed.size === 0 && scope.pending.size === 0) proceed()
    else void ask(proceed)
  }
  return { scope, guard }
}

const CLOSE_QUESTION = {
  title: 'Đóng khi còn ô chưa lưu được',
  message: 'Còn ô chưa lưu được. Đóng thì mất giá trị vừa nhập ở ô đó.',
  confirmLabel: 'Đóng, không lưu',
  cancelLabel: 'Ở lại',
}

/**
 * Một chỗ dùng chung cho MỌI ô tự lưu của Đơn hàng sản xuất (A1 chốt 29/12). Lưu hỏng thì ô giữ giá trị vừa nhập, nhãn
 * *Tự lưu* đổi thành *Chưa lưu được* kèm *Thử lại* (`AutoSaveMark`) và đứng yên tới khi lưu được hoặc người dùng đổi về giá
 * trị cũ. Máy chủ từ chối thì hiện đúng câu của máy chủ; `field` là tên ô để lấy câu lỗi riêng của ô đó.
 */
export function useAutoSave<T>(send: (value: T) => Promise<unknown>, field = ''): AutoSave<T> {
  const [failed, setShown] = useState<AutoSave<T>['failed']>(null)
  const scope = useContext(AutoSaveScopeContext)
  const [token] = useState(() => ({}))
  const mounted = useRef(false)
  //  Hai lượt lưu chồng nhau thì chỉ kết quả của lượt sau cùng được tính.
  const turn = useRef(0)

  useEffect(() => {
    mounted.current = true
    return () => {
      mounted.current = false
      unsaved.delete(token)
      scope?.failed.delete(token)
      notify()
    }
  }, [scope, token])

  /** Ghi vào sổ chung NGAY, không chờ vẽ lại: cửa đóng hộp xét liền sau khi lượt lưu có kết quả. */
  const setFailed = (next: AutoSave<T>['failed']) => {
    if (!mounted.current) return
    for (const set of [unsaved, scope?.failed]) {
      if (next) set?.add(token)
      else set?.delete(token)
    }
    notify()
    setShown(next)
  }

  const save = (value: T) => {
    const mine = ++turn.current
    const run: Promise<unknown> = send(value)
      .then(
        () => mine === turn.current && setFailed(null),
        (error: unknown) => mine === turn.current && setFailed({ value, text: failText(error, field) }),
      )
      .finally(() => scope?.pending.delete(run))
    scope?.pending.add(run)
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
