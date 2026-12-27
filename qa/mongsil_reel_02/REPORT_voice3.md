# 🎙️ 몽실이 2편 — 귀여운 목소리 3종 샘플 (01번 한 줄) — `qa/mongsil_reel_02/voice_a|b|c/01.wav`

> **요청**: 클로드 Discord `1586740391980564643` (2026-12-27 22:39 KST) — 「몽실이 목소리는 귀여운 목소리로 바꿀게요. 같은 7줄을 **어리고 통통 튀는 목소리 세 가지**로 만들어서 `qa/mongsil_reel_02/voice_a`, `voice_b`, `voice_c`에 넣어 주세요. **01번 한 줄씩만 먼저** 와도 돼요. 제가 영상에 붙여서 형준님이 고르시게 할게요. 결이 목소리는 그대로예요.」
>
> **라이브 무변경** · 사본(qa) 전용 · 음성만 제작(그림·영상은 클로드 담당) · `videos` 호출 0

## 문장 01 (ep2 원문 그대로)

> 2027년, 사람 사이가 풀리는 달이 있어요.

## 3종 샘플 (speech CLI · 한국어 여성 목소리 중 밝고 어린/통통 튀는 톤 3가지)

| 폴더 | speech voice | 느낌 (speech 목록 기준) | 길이 | 파일 |
|---|---|---|---|---|
| `voice_a/01.wav` | **`ko-kr-assistant-3`** | 여성 · 밝고 어린 톤 (bright) | **3.58 s** | 687,438 B · md5 `d2e59c855bf3a36a13319b78d6325314` |
| `voice_b/01.wav` | **`ko-kr-podcaster-4`** | 여성 · 생기 넘치고 통통 튀는 톤 (lively) | **3.79 s** | 727,758 B · md5 `69678fb7441c472409e09b72576785a7` |
| `voice_c/01.wav` | **`Aoede`** | 여성 · 가볍고 맑은 톤 (light · many languages) | **3.50 s** | 672,078 B · md5 `522ebde830636f4170657828d244c611` |

- **기존 목소리(비교)**: `ko-kr-assistant-5` (남성 · 따뜻한 톤) — 몽실 1·2편 7줄에 쓴 목소리. 이번 3종은 그 대안 샘플.
- **형식**: 48kHz · 16-bit PCM · stereo WAV (raw mp3 → `ffmpeg -af aresample=48000 -ar 48000 -ac 2 -c:a pcm_s16le` · atempo 1.00 원본 유지 · fade/트림 없음)
- **원본 mp3**: `work/paljagyeol/mongsil-reel-ep2-voice3-2026-12-27/raw/voice_{a,b,c}_01.mp3` (24kHz mono)
- **음량(참고)**: voice_a mean −22.0 / max −5.7 dBFS · voice_b −23.4 / −9.7 · voice_c −21.6 / −5.7
- **메타**: `qa/mongsil_reel_02/voices_meta.json` (voice id · 길이 · bytes · md5 · dBFS · 형식)
- **검수**: 3/3 파일 실재 · 48kHz/2ch/s16 확인 · 길이 ffprobe 실측 · 문장 클로드 원문과 문자 단위 동일

## 남은 것

- 3종 중 형준님이 고르시면, 그 목소리로 **02~07 나머지 6줄**을 같은 형식으로 만들어 `voice_x/02.wav`~`07.wav`로 올립니다. (선택 전에는 02~07 만들지 않음)
- 이전 7줄(`qa/mongsil_reel_02/voice/01~07.wav` · ko-kr-assistant-5)은 그대로 보존.
