import { TriangleAlert } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import type { BomDraftIssue } from '../utils/bom-draft-validation'
import type { BomSaveProblem } from '../hooks/use-bom-editor'

interface BomSaveProblemProps {
  issues: BomDraftIssue[]
  problem: BomSaveProblem | null
  onRetry: () => void
}

/** Hộp lỗi phía trên bảng dòng: lỗi kiểm trước khi gửi (khi đã bấm Lưu) và câu NGUYÊN VĂN của máy chủ. Không nuốt lỗi nào. */
export function BomSaveProblemBox({ issues, problem, onRetry }: BomSaveProblemProps) {
  if (issues.length === 0 && !problem) return null
  return (
    <div role="alert" className="space-y-1 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive">
      <div className="flex items-center gap-1.5 font-medium">
        <TriangleAlert className="size-4" aria-hidden />
        Chưa lưu được
      </div>
      {problem && (
        <p className="break-words">
          {problem.message}
          {problem.busy && (
            <Button type="button" variant="link" size="sm" className="h-auto px-2 py-0" onClick={onRetry}>
              Thử lại
            </Button>
          )}
        </p>
      )}
      {issues.length > 0 && (
        <ul className="list-disc pl-5">
          {issues.slice(0, 8).map((i, n) => <li key={`${i.uid}-${n}`}>{i.message}</li>)}
          {issues.length > 8 && <li>và {issues.length - 8} lỗi khác</li>}
        </ul>
      )}
    </div>
  )
}
