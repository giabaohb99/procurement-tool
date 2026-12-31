/** Màu nhãn hành động của nhật ký nghiệp vụ; mã không có ở đây dùng `DEFAULT_ACTION_TONE`. */
export const ACTION_TONES: Record<string, string> = {
  create: 'border-emerald-500 text-emerald-600 bg-emerald-50 dark:bg-emerald-950/40',
  update: 'border-blue-500 text-blue-600 bg-blue-50 dark:bg-blue-950/40',
  delete: 'border-rose-500 text-rose-600 bg-rose-50 dark:bg-rose-950/40',
  submitted: 'border-amber-500 text-amber-600 bg-amber-50 dark:bg-amber-950/40',
  approved: 'border-emerald-500 text-emerald-600 bg-emerald-50 dark:bg-emerald-950/40',
  rejected: 'border-rose-500 text-rose-600 bg-rose-50 dark:bg-rose-950/40',
  formula_view_denied: 'border-rose-500 text-rose-600 bg-rose-50 dark:bg-rose-950/40',
  paid: 'border-teal-500 text-teal-600 bg-teal-50 dark:bg-teal-950/40',
  cancelled: 'border-slate-400 text-slate-600 bg-slate-100 dark:bg-slate-800',
}

export const DEFAULT_ACTION_TONE = 'border-slate-300 text-slate-600 bg-slate-50'
