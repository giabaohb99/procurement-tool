import type { Control, FieldErrors, UseFormRegister, UseFormWatch } from 'react-hook-form'

import { CollapsibleSection } from '@/shared/ui/collapsible-section'
import { FormSection, useFormSectionContext } from '@/shared/ui/form-section'
import { cn } from '@/shared/utils/cn'
import { CrudField } from './crud-field'
import { getPath } from './field-path'
import { resolveFormFields } from './resolve-form-fields'
import type { CrudFormField, CrudFormFieldsSpec, CrudRecord } from './types'

interface CrudFormFieldsProps {
  /** Mảng ô, hoặc HÀM của giá trị đang nhập — xem `CrudFormFieldsSpec`. */
  fields: CrudFormFieldsSpec
  register: UseFormRegister<CrudRecord>
  control: Control<CrudRecord>
  errors: FieldErrors<CrudRecord>
  watch: UseFormWatch<CrudRecord>
  /** Câu mô tả của từng nhóm, khai ở `CrudConfig.formSections`. */
  divided?: boolean
  /** Tên nhóm gập sẵn, xem `CrudConfig.collapsedSections`. */
  collapsed?: string[]
  sectionHints?: Record<string, string>
  /** Ô này có bị khóa không — mỗi màn một luật (tạo mới / thiếu quyền / `readonlyOnEdit`). */
  isReadonly: (field: CrudFormField) => boolean
  /** Ô không dựng ở màn này (`hiddenOnEdit`); bỏ trống = dựng hết. */
  isHidden?: (field: CrudFormField) => boolean
}

/**
 * LƯỚI Ô của form CRUD — dùng chung cho trang chi tiết và hộp thoại.
 *
 * Tách ra khỏi hai chỗ gọi vì chúng vốn dựng cùng một lưới; để hai bản chép thì
 * thêm một tính năng là phải nhớ sửa cả hai, và bản quên sửa sẽ im lặng lệch đi.
 *
 * Ba việc nó làm hơn một vòng `map`:
 *
 * 1. **Chia nhóm theo `field.section`** — form 15 ô bày phẳng thì người khai
 *    không biết ô nào ăn với ô nào. Nhóm có tên thì thành một THẺ có viền, chứ
 *    không phải một dòng chữ mờ: đường kẻ mảnh không đủ để mắt thấy đâu là ranh
 *    giới, nên cụm dưới vẫn đọc như phần đuôi của cụm trên.
 * 2. **Tách CÔNG TẮC khỏi lưới ô nhập** — hai thứ này cao thấp khác nhau, xếp
 *    xen kẽ trong lưới hai cột là hàng nào cũng so le và hàng lẻ chừa một lỗ
 *    trắng bằng nửa màn hình (đúng lỗi phải sửa ở màn *Loại nghỉ*, 07/09/2026).
 *    Ô nhập đi một lưới, công tắc đi lưới RIÊNG bên dưới — mỗi rổ tự đều nhau
 *    nên không còn hàng nào so le.
 * 3. **Ẩn ô theo `field.showWhen`** — ô chỉ có nghĩa ở một nhánh cấu hình thì
 *    nhánh khác không dựng. Theo dõi bằng `watch()` nên ẩn/hiện ngay lúc gõ.
 * 4. **Dựng ô theo giá trị đang nhập** (`fields` khai bằng hàm) — biểu mẫu mà
 *    bộ ô chưa biết trước lúc viết config, xem `resolveFormFields`.
 *
 * ⚠️ Việc thứ 4 cố ý làm Ở ĐÂY chứ không ở hai màn gọi tới. Component này vốn
 * đã gọi `watch()` cho `showWhen`, nên dựng ô ở đây không thêm một lượt vẽ nào;
 * làm ở `CrudDetailPage` thì cả trang — kể cả tab, dòng thời gian, thẻ danh
 * tính — vẽ lại sau MỖI phím gõ.
 *
 * ⚠️ Thứ tự khai trong `formFields` được giữ **trong từng rổ**; hai rổ (ô nhập /
 * công tắc) thì **rổ nào lên trước do ô ĐẦU TIÊN của nhóm quyết định** — xem
 * `renderGroup`. Cần một công tắc nằm CHÍNH GIỮA các ô nhập thì vẫn phải tách nó
 * sang nhóm riêng, đừng trông vào thứ tự khai.
 */
export function CrudFormFields({
  fields,
  register,
  control,
  errors,
  watch,
  sectionHints,
  divided,
  collapsed,
  isReadonly,
  isHidden,
}: CrudFormFieldsProps) {
  //  Theo dõi TOÀN BỘ form: `showWhen` là hàm của người khai config, không khai
  //  trước nó đọc ô nào. Form danh mục cỡ chục ô nên chi phí vẽ lại không đáng kể.
  const values = watch()
  //  Vùng phẳng kiểu ERPNext (`CrudConfig.detailLayout = 'flat'`, duoc-CR-716): nhóm thành dải ngăn bằng đường kẻ,
  //  gập / mở được; lưới lên 3 cột khi chỗ chứa đủ rộng. Ngoài vùng đó (hộp thoại, màn kiểu thẻ) giữ khuôn thẻ cũ.
  const sectionContext = useFormSectionContext()
  const flat = sectionContext.variant === 'flat'
  const resolved = resolveFormFields(fields, values)
  const visible = resolved.filter((field) => !isHidden?.(field) && (!field.showWhen || field.showWhen(values)))

  //  Gom theo DẢI LIÊN TIẾP, không gom theo tên nhóm. Gom theo tên thì ô không
  //  khai nhóm nằm ở CUỐI form bị kéo ngược lên đầu — nhập chung với cụm không
  //  tên mở màn — và người khai config không cách nào xếp "Ghi chú" xuống dưới
  //  cùng. Dải liên tiếp giữ đúng thứ tự khai, đọc đúng như lúc viết config.
  const groups: { section: string; fields: CrudFormField[] }[] = []
  for (const field of visible) {
    const key = field.section ?? ''
    const last = groups[groups.length - 1]
    if (last && last.section === key) last.fields.push(field)
    else groups.push({ section: key, fields: [field] })
  }

  const renderGroup = (group: CrudFormField[]) => {
    const inputs = group.filter((field) => field.type !== 'switch')
    const switches = group.filter((field) => field.type === 'switch')

    //  ⚠️ RỔ NÀO LÊN TRƯỚC do ô ĐẦU TIÊN người khai config viết ra quyết định.
    //  Bản cũ luôn để ô nhập lên trên, nên ở cụm *"Quỹ phép và lương"* ô "Hạn
    //  mức mỗi năm" — thứ chỉ hiện ra khi bật công tắc "Trừ vào quỹ phép năm" —
    //  lại nằm PHÍA TRÊN chính cái công tắc mở nó: bật một nút ở dưới thì một ô
    //  mọc ra ở trên, ngoài tầm mắt đang nhìn. Ô phụ thuộc phải đứng sau ô chi
    //  phối nó, và thứ tự khai trong config đã nói đúng điều đó rồi.
    const switchesFirst = group[0]?.type === 'switch'

    //  Bố cục phẳng lên 3 cột chỉ khi nhóm có từ 3 ô nửa dòng trở lên: nhóm chỉ 2 ô (Mã + Tên) mà chia 3 cột thì
    //  chừa một cột trống bên phải, mép phải so le với ô Ghi chú tràn dòng ngay dưới (báo 03/11/2026, Thêm chính sách).
    const halfWidthCount = inputs.filter((field) => !field.fullWidth && field.type !== 'textarea').length
    const hasMobilePair = inputs.some((field) => field.mobileHalf)
    const inputGrid = inputs.length > 0 && (
      <div
        className={cn(
          'grid grid-cols-1 gap-4 @md:grid-cols-2',
          hasMobilePair && '@[20rem]:grid-cols-2 @max-md:gap-x-2.5',
          flat && 'gap-x-6 gap-y-3',
          flat && halfWidthCount >= 3 && '@4xl:grid-cols-3',
        )}
      >
        {inputs.map((field) => (
          <CrudField
            key={field.name}
            field={field}
            register={register}
            control={control}
            errors={errors}
            isReadonly={isReadonly(field)}
            cellClassName={hasMobilePair && !field.mobileHalf ? '@[20rem]:col-span-2 @md:col-span-1' : undefined}
          />
        ))}
      </div>
    )

    const switchGrid = switches.length > 0 && (
      <div
        className={cn(
          'grid grid-cols-1 gap-2.5 @2xl:grid-cols-2',
          flat && 'gap-x-6 gap-y-1 @md:grid-cols-2 @4xl:grid-cols-3',
        )}
      >
        {switches.map((field) => (
          <CrudField
            key={field.name}
            field={field}
            register={register}
            control={control}
            errors={errors}
            isReadonly={isReadonly(field)}
          />
        ))}
      </div>
    )

    return (
      <>
        {switchesFirst ? switchGrid : inputGrid}
        {switchesFirst ? inputGrid : switchGrid}
      </>
    )
  }

  //  ⚠️ `@container` + ngưỡng `@md` / `@2xl`: lưới bám bề rộng CHỖ CHỨA, không
  //  bám bề rộng MÀN HÌNH. Cùng một form chạy ở hai nơi rộng hẹp khác hẳn nhau —
  //  trang chi tiết rộng cả nghìn điểm ảnh, còn hộp thoại thêm mới chỉ hơn 500.
  //  Dùng `sm:` (ngưỡng theo màn hình) thì mở hộp thoại trên màn 24" vẫn ra hai
  //  cột, mỗi cột hơn 200 điểm ảnh: chú thích của một công tắc xuống ba dòng và
  //  hàng đó chật cứng.
  if (flat) {
    return (
      <div className="@container">
        {groups.map(({ section, fields: group }, index) =>
          section ? (
            <FormSection key={section} title={section}>
              <div className="col-span-full space-y-4">
                {sectionHints?.[section] && (
                  <p className="-mt-2 text-xs text-muted-foreground">{sectionHints[section]}</p>
                )}
                {renderGroup(group)}
              </div>
            </FormSection>
          ) : (
            <div
              key={`plain-${index}`}
              className={cn('space-y-4 border-b py-4', sectionContext.inset && 'px-4 sm:px-6')}
            >
              {renderGroup(group)}
            </div>
          ),
        )}
      </div>
    )
  }

  return (
    <div className="@container space-y-5">
      {groups.map(({ section, fields: group }, index) => {
        //  Nhóm KHÔNG TÊN (màn chưa chia nhóm, cụm nhận dạng mở màn, hay mấy ô
        //  lặt vặt ở cuối) dựng trần, không viền: bọc vào thẻ nữa là thẻ lồng
        //  trong thẻ, mà tiêu đề của nó thì không có gì để ghi.
        if (!section) {
          return (
            <div key={`plain-${index}`} className="space-y-4">
              {renderGroup(group)}
            </div>
          )
        }
        //  Nhóm ô ít dùng: gập sẵn nhưng nói rõ còn mấy ô có dữ liệu; có ô sai bên trong thì tự mở để thấy câu lỗi.
        if (collapsed?.includes(section)) {
          const filled = group.filter((field) => ![undefined, null, ''].includes(getPath(values, field.name) as never)).length
          return (
            <CollapsibleSection
              key={section}
              title={section}
              summary={filled > 0 ? `${filled} ô đã nhập` : group.map((field) => field.label).join(', ')}
              defaultOpen={false}
              forceOpen={group.some((field) => getPath(errors, field.name) !== undefined)}
            >
              <div className="space-y-4 px-3 py-3.5 sm:px-4 sm:py-4">{renderGroup(group)}</div>
            </CollapsibleSection>
          )
        }
        //  ⚠️ **Lề trong hẹp lại ở khổ điện thoại.** Form này lồng BA lớp khung —
        //  thẻ form (`CrudDetailPage`) › nhóm có tên (chỗ này) › ô công tắc
        //  (`CrudField`) — và lề của cả ba cộng lại: đo trên màn 390px thì câu
        //  giải thích của một công tắc chỉ còn **208px, tức 53% bề ngang màn
        //  hình**, phần còn lại là lề với viền (báo 09/09/2026). Từng lớp nhìn
        //  riêng đều hợp lý, cái sai chỉ lộ ra khi cộng dồn — nên phải sửa cả ba
        //  chỗ, sửa một chỗ thì không đủ để thấy khác.
        return (
          <section
            key={section}
            className={divided ? 'border-t pt-5 first:border-0 first:pt-0' : 'rounded-lg border bg-card'}
          >
            <header className={divided ? 'mb-4' : 'border-b bg-muted/30 px-3 py-2.5 sm:px-4'}>
              <h3 className="text-sm font-semibold">{section}</h3>
              {sectionHints?.[section] && (
                <p className="mt-0.5 text-xs text-muted-foreground">{sectionHints[section]}</p>
              )}
            </header>
            <div className={cn('space-y-4', !divided && 'px-3 py-3.5 sm:px-4 sm:py-4')}>
              {renderGroup(group)}
            </div>
          </section>
        )
      })}
    </div>
  )
}
