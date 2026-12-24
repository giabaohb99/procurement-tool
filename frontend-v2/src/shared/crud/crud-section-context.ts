import { createContext, useContext } from 'react'

/**
 * Khối con đang nằm trong một THẺ GẬP của trang chi tiết (`CrudTab.sectionOf`, duoc-CR-897): thẻ đã có khung và tên, nên khối
 * con tự bỏ khung và tiêu đề của mình, kẻo khung lồng khung và tên đọc hai lần.
 */
export const CrudSectionContext = createContext(false)

export function useInCrudSection(): boolean {
  return useContext(CrudSectionContext)
}
