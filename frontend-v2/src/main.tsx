import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { App } from '@/app/bootstrap/app'
import './index.css'

//  Mở bằng địa chỉ IP nội bộ qua http thì trình duyệt không có `crypto.randomUUID` (chỉ có ở https và localhost), trong khi bộ lọc, tệp
//  đính kèm dùng nó để đặt mã tạm. `getRandomValues` thì ở đâu cũng có.
if (!crypto.randomUUID) {
  crypto.randomUUID = () =>
    '10000000-1000-4000-8000-100000000000'.replace(/[018]/g, (digit) =>
      (Number(digit) ^ (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (Number(digit) / 4)))).toString(16),
    ) as ReturnType<Crypto['randomUUID']>
}

const container = document.getElementById('root')
if (!container) throw new Error('Không tìm thấy phần tử #root trong index.html')

createRoot(container).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
