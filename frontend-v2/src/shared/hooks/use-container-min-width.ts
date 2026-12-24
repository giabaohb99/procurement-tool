import { useEffect, useRef, useState, type RefObject } from 'react'

/** Khung chứa có rộng từ `minWidth` (px) trở lên không. Chỉ dùng khi phải đổi CÁCH CHIA dữ liệu; đổi kiểu dáng thì dùng container query của Tailwind. */
export function useContainerMinWidth<T extends HTMLElement>(minWidth: number): [RefObject<T | null>, boolean] {
  const ref = useRef<T>(null)
  const [matches, setMatches] = useState(false)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const observer = new ResizeObserver(() => setMatches(el.clientWidth >= minWidth))
    observer.observe(el)
    return () => observer.disconnect()
  }, [minWidth])
  return [ref, matches]
}
