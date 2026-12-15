import { useEffect, useState } from 'react'
import { fetchBomSource } from '../../api/packaging-cost'

/**
 * duoc-CR-825 — dải thông báo nguồn định mức của cụm Giá nguyên vật liệu (bản v1, chỉ báo — không thêm tính năng).
 * Công tắc `packaging_bom_source_shared` TẮT, chưa tải xong hoặc lỗi (kể cả 403): không hiện gì. BẬT: năm màn tính báo định mức đang
 * đọc từ bảng định mức chung ở phần Sản phẩm kèm số mã bảng cũ chưa phủ; màn Định mức bao bì cũ (`legacy`) báo sửa ở đây không đổi giá.
 * Chữ giống bản `frontend-v2` (`packaging-bom-source-notice.tsx`).
 */
export default function PackagingBomSourceNotice({ legacy = false }: { legacy?: boolean }) {
  const [info, setInfo] = useState<{ shared: boolean; uncovered: number } | null>(null)
  useEffect(() => {
    let alive = true
    fetchBomSource().then((d) => { if (alive) setInfo(d) }).catch(() => { if (alive) setInfo(null) })
    return () => { alive = false }
  }, [])
  if (!info?.shared) return null
  return (
    <div role="status" className="pkg-bom-source-notice" style={{
      display: 'flex', alignItems: 'flex-start', gap: 8, marginBottom: legacy ? 0 : 12, padding: '8px 12px', maxWidth: legacy ? 460 : undefined,
      fontSize: 12.5, background: 'var(--amber-bg)', color: 'var(--text)', border: '1px solid var(--amber)', borderRadius: 6,
    }}>
      <i className="ti ti-info-circle" style={{ color: 'var(--amber)', marginTop: 1 }} />
      <div>
        <div>{legacy
          ? 'Giá nguyên vật liệu đang đọc định mức ở phần Sản phẩm. Sửa ở màn này không làm đổi giá.'
          : 'Định mức đang đọc từ bảng định mức chung ở phần Sản phẩm.'}</div>
        {info.uncovered > 0 && (
          <div style={{ fontWeight: 600 }}>
            {info.uncovered.toLocaleString('vi-VN')} mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm nên không được tính.
          </div>
        )}
      </div>
    </div>
  )
}
