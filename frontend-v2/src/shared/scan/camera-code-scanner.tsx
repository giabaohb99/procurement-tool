import { CameraOff } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

import { cn } from '@/shared/utils/cn'
import { loadCodeDetector } from './code-detector'

/** Nhịp đọc: đủ nhanh để thấy tức thì mà không ngốn pin điện thoại. */
const SCAN_INTERVAL_MS = 200
/** Tem còn nằm trong khung thì không báo lại cùng một mã. */
const SAME_CODE_PAUSE_MS = 3000

type CameraState = 'starting' | 'scanning' | 'insecure' | 'blocked' | 'missing' | 'failed'

const STATE_TEXT: Record<CameraState, string> = {
  starting: 'Đang mở camera…',
  scanning: 'Đưa mã vào giữa khung',
  insecure: 'Trình duyệt chỉ mở camera trên địa chỉ https. Hãy dùng ô nhập bên dưới.',
  blocked: 'Camera đang bị chặn. Mở lại quyền camera cho trang này trong cài đặt trình duyệt.',
  missing: 'Không tìm thấy camera trên máy này.',
  failed: 'Không mở được camera. Đóng ứng dụng khác đang dùng camera rồi thử lại.',
}

function getCameraErrorState(error: unknown): CameraState {
  const name = error instanceof DOMException ? error.name : ''
  if (name === 'NotAllowedError') return 'blocked'
  if (name === 'NotFoundError') return 'missing'
  return 'failed'
}

/** Khung camera đọc mã liên tục (duoc-CR-889). Gỡ khỏi trang là tắt camera. */
export function CameraCodeScanner({ onDetect }: { onDetect: (value: string) => void }) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const detectRef = useRef(onDetect)
  const [state, setState] = useState<CameraState>('starting')
  useEffect(() => {
    detectRef.current = onDetect
  })

  useEffect(() => {
    let isStopped = false
    let stream: MediaStream | null = null
    let timer = 0
    let last = { value: '', at: 0 }

    async function run() {
      const video = videoRef.current
      if (!video) return
      if (!navigator.mediaDevices?.getUserMedia) return setState('insecure')
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } },
        })
        if (isStopped) return stopCamera()
        video.srcObject = stream
        await video.play()
        const detector = await loadCodeDetector()
        if (isStopped) return
        setState('scanning')
        const read = async () => {
          const found = await detector.detect(video).catch(() => [])
          if (isStopped) return
          const value = found[0]?.rawValue.trim() ?? ''
          const now = Date.now()
          if (value && (value !== last.value || now - last.at > SAME_CODE_PAUSE_MS)) {
            navigator.vibrate?.(60)
            detectRef.current(value)
          }
          if (value) last = { value, at: now }
          timer = window.setTimeout(() => void read(), SCAN_INTERVAL_MS)
        }
        await read()
      } catch (error) {
        stopCamera()
        if (!isStopped) setState(getCameraErrorState(error))
      }
    }
    function stopCamera() {
      stream?.getTracks().forEach((track) => track.stop())
    }

    void run()
    return () => {
      isStopped = true
      window.clearTimeout(timer)
      stopCamera()
    }
  }, [])

  const isLive = state === 'starting' || state === 'scanning'
  return (
    <div className="relative aspect-[4/3] w-full overflow-hidden rounded-lg bg-black">
      <video ref={videoRef} muted playsInline aria-label="Hình từ camera" className={cn('size-full object-cover', !isLive && 'hidden')} />
      {isLive ? (
        <>
          <div aria-hidden className="pointer-events-none absolute inset-x-[12%] inset-y-[18%] rounded-lg border-2 border-white/80" />
          <p role="status" className="absolute inset-x-0 bottom-0 bg-black/50 px-3 py-1.5 text-center text-sm text-white">{STATE_TEXT[state]}</p>
        </>
      ) : (
        <div role="alert" className="flex size-full flex-col items-center justify-center gap-2 px-6 text-center text-sm text-white">
          <CameraOff className="size-6" aria-hidden />
          {STATE_TEXT[state]}
        </div>
      )}
    </div>
  )
}
