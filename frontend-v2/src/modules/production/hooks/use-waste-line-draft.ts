import { useRef, useState, type FocusEvent, type KeyboardEvent } from 'react'

import { BOM_WASTE_BASIS_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import type { WasteLineInput } from '../types/bom-waste'

const EMPTY: WasteLineInput = { name: '', qty: 0, basis: BOM_WASTE_BASIS_CODE.PER_RUN }

/** Khung của một dòng khoản: hàng của bảng, hoặc thẻ ở khổ điện thoại. */
const LINE_SELECTOR = 'tr, li'

/**
 * Dòng trống để gõ khoản mới. Enter thì lưu và mở dòng kế, rời khỏi dòng thì lưu và đóng; chưa gõ tên thì đóng mà không lưu gì.
 * `onAdd` trả `false` khi không thêm được (nơi gọi đã báo lỗi): dòng đang gõ giữ nguyên.
 */
export function useWasteLineDraft(onAdd: (input: WasteLineInput) => Promise<boolean>) {
  const once = useSingleFlight()
  const [draft, setDraft] = useState<WasteLineInput | null>(null)
  const nameRef = useRef<HTMLInputElement>(null)
  const isSelectOpen = useRef(false)

  const submit = (keepOpen: boolean) =>
    once(async () => {
      if (!draft) return
      const name = draft.name.trim()
      if (!name) {
        if (keepOpen) nameRef.current?.focus()
        else setDraft(null)
        return
      }
      if (!(await onAdd({ ...draft, name }))) return
      //  Về ô tên TRƯỚC khi xóa trống: ô số lượng đang gõ dở ghi lại số của nó lúc mất focus, xóa trước thì khoản kế dính số của khoản vừa thêm.
      if (keepOpen) nameRef.current?.focus()
      setDraft(keepOpen ? EMPTY : null)
    })

  return {
    draft,
    nameRef,
    change: (part: Partial<WasteLineInput>) => setDraft((d) => d && { ...d, ...part }),
    cancel: () => setDraft(null),
    /** Mở dòng trống; đang gõ dở thì lưu dòng đó rồi mở dòng kế. */
    start: () => (draft ? void submit(true) : setDraft(EMPTY)),
    setSelectOpen: (isOpen: boolean) => {
      isSelectOpen.current = isOpen
    },
    /** Gắn vào khung bọc các ô của dòng. */
    fieldEvents: {
      onKeyDown: (event: KeyboardEvent<HTMLElement>) => {
        //  Bộ gõ tiếng Việt dùng Enter để chốt chữ đang ghép; nút và ô chọn tự nhận phím của nó.
        if (event.nativeEvent.isComposing || !(event.target instanceof HTMLInputElement)) return
        if (event.key === 'Enter') {
          event.preventDefault()
          void submit(true)
        } else if (event.key === 'Escape') setDraft(null)
      },
      onBlur: (event: FocusEvent<HTMLElement>) => {
        const line = event.target.closest(LINE_SELECTOR)
        //  Danh sách của ô chọn vẽ ngoài dòng nhưng sự kiện vẫn nổi về đây; đổi sang tab khác của trình duyệt cũng phát blur.
        if (!line?.contains(event.currentTarget) || line.contains(event.relatedTarget) || isSelectOpen.current || document.activeElement === event.target) return
        void submit(false)
      },
    },
  }
}

export type WasteLineDraft = ReturnType<typeof useWasteLineDraft>
