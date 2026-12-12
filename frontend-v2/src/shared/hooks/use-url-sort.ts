import { useSearchParams } from 'react-router-dom'

/**
 * Trạng thái sắp xếp của màn danh sách, giữ trên URL bằng cặp `sort_by` /
 * `sort_dir` — cùng khuôn với `CrudListPage` và các trang thu mua viết tay
 * (bao-CR-300, ticket 21). Trả về đúng bộ ba để cắm thẳng vào `DataTable`:
 *
 *   const { sortBy, sortDir, handleSortChange } = useUrlSort()
 *   <DataTable sortBy={sortBy} sortDir={sortDir} onSortChange={handleSortChange} />
 *
 * Trang tự lo phần gắn vào tham số API (bọc `if (sortBy)` rồi mới gắn
 * `sort_by`/`sort_dir` — khóa rỗng nghĩa là để backend xếp theo mặc định).
 *
 * `prefix` dành cho bảng nằm TRONG MỘT TAB của trang chi tiết (vd tab Tồn kho của màn chi tiết kho): nhiều bảng chung một
 * đường dẫn thì mỗi bảng ghi cặp tham số riêng (`ton.sort_by`), xếp bảng này không làm xếp lại bảng kia. Tên gửi máy chủ
 * vẫn là `sort_by` / `sort_dir`, do trang tự gắn.
 */
export function useUrlSort(prefix = '') {
  const [searchParams, setSearchParams] = useSearchParams()
  const byKey = `${prefix}sort_by`
  const dirKey = `${prefix}sort_dir`

  const sortBy = searchParams.get(byKey) || ''
  const sortDir = (searchParams.get(dirKey) as 'asc' | 'desc') || 'asc'

  const handleSortChange = (newSortBy: string, newSortDir: 'asc' | 'desc') => {
    const next = new URLSearchParams(searchParams)
    //  Khóa cột rỗng = nhịp "thôi sắp xếp" của tiêu đề cột. Phải XÓA tham số
    //  chứ đừng ghi chuỗi rỗng, kẻo đường dẫn gửi cho nhau còn dính
    //  `?sort_by=&sort_dir=asc`, đọc như đang sắp xếp theo một cột không tên.
    if (newSortBy) {
      next.set(byKey, newSortBy)
      next.set(dirKey, newSortDir)
    } else {
      next.delete(byKey)
      next.delete(dirKey)
    }
    setSearchParams(next)
  }

  return { sortBy, sortDir, handleSortChange }
}
