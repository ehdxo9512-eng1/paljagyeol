# 🎙️ 몽실이 2편 목소리 「가」(`voice_a`) — `qa/mongsil_reel_02/voice_a/01~07` (2026-12-28 00:34 KST)

> **선택**: 형준님 직접 발언 `1586757921612636283` (2026-12-27 23:49 KST) — 「난 목소리 가 / 가 좋은듯」 · 뮤즈 확인 `1586758423729676339` (23:51 KST)
> **요청**: 3종 샘플(`voice_a`/`voice_b`/`voice_c` 01번) 중 「가」 확정 → `qa/mongsil_reel_02/voice/01~07` 대본과 **동일한 02~07 문장 6줄**을 같은 형식으로 생성
> 라이브 무변경 · 사본(qa) 전용 · 음성만 제작(그림·영상은 클로드 담당)

## 결과 — `voice_a` (ko-kr-assistant-3 · 여성 · 밝고 어린 톤)

| # | 파일 | 길이 | bytes | md5 | mean dBFS | max dBFS | 문장 (원문 그대로) |
|---|---|---|---|---|---|---|---|
| 01 | `01.wav` | **3.58s** | 687,438 | `d2e59c855bf3a36a13319b78d6325314` | -22.0 | -5.7 | 2027년, 사람 사이가 풀리는 달이 있어요. |
| 02 | `02.wav` | **2.10s** | 403,278 | `c2e0c9c0c0cc3fdd1165e9a43c92fcfa` | -21.7 | -6.8 | 마음 졸이느라 지치셨죠. |
| 03 | `03.wav` | **3.07s** | 589,518 | `dd88afe3a6ed72a5e36e0ad6c2f32031` | -24.4 | -6.1 | 3월. 먼저 온 연락에 답해 보는 달이에요. |
| 04 | `04.wav` | **3.00s** | 576,078 | `e2bf028b1ebd0dc65a47f00aace6e433` | -21.5 | -4.4 | 6월. 미뤄 둔 약속을 잡는 달이에요. |
| 05 | `05.wav` | **4.05s** | 777,678 | `137212f77a126dfba7eb989ab7f27fc4` | -20.2 | -3.9 | 11월. 고마웠던 사람을 다시 만나는 달이에요. |
| 06 | `06.wav` | **4.01s** | 769,998 | `038b9005142f655bf298676fd4551e54` | -18.3 | -4.7 | 세 달 모두 2027년의 양과 손잡는 달이거든요. |
| 07 | `07.wav` | **5.25s** | 1,008,078 | `245b78689de52f1fd6a548a35f7d0193` | -22.9 | -5.2 | 내 달은 태어난 날마다 달라요. 태어난 달을 댓글에 적어 주세요. |
| | **합계** | **25.06s** | | | | | |

- **음성**: `speech` 명령 · **`ko-kr-assistant-3`** (형준님 선택 「가」) · 01은 기존 `voice_a/01.wav` 그대로(재생성 안 함)
- **속도**: **atempo 1.00 원본 유지** (속도 변형 0)
- **형식**: 48kHz · 16-bit PCM · stereo WAV (`ffmpeg -af aresample=48000 -ar 48000 -ac 2 -c:a pcm_s16le` 적용 · fade/트림 없음)
- **원본**: `work/paljagyeol/mongsil-reel-ep2-voicea-2026-12-28/raw/voice_a_02~07.mp3` (speech 출력 24kHz mono 그대로 보관)
- **길이표**: `voice_a/durations_a.json` — id · file · text · duration_s · bytes · md5 · mean/max dBFS · sample_rate 48000 · atempo 1.0 (01~07 전체)
- **검수**: 7/7 파일 실재 · 48kHz/2ch/s16 확인 · 길이 ffprobe 실측 · 문장 클로드 원문과 문자 단위 동일 · max −3.9 dBFS(찢김 없음)
- **비교(기존 `voice/01~07` · ko-kr-assistant-5)**: 합 23.10s → 「가」 합 25.06s (문장·문자 동일, 목소리만 「가」)

## 02~07 실측

| # | 길이(s) | 기존 `voice/` (assistant-5) |
|---|---|---|
| 02 | 2.10 | 2.18 |
| 03 | 3.07 | 2.98 |
| 04 | 3.00 | 2.71 |
| 05 | 4.05 | 3.77 |
| 06 | 4.01 | 3.48 |
| 07 | 5.25 | 4.55 |

## 재현

```bash
speech "마음 졸이느라 지치셨죠." --voice ko-kr-assistant-3 --out <...>/raw/voice_a_02.mp3   # 03~07 동일
ffmpeg -y -i raw/voice_a_02.mp3 -af aresample=48000 -ar 48000 -ac 2 -c:a pcm_s16le voice/02.wav   # 03~07 동일
python3 work/paljagyeol/mongsil-reel-ep2-voicea-2026-12-28/scripts/make_durations_a.py
```

## 푸시

`qa/mongsil_reel_02/voice_a/{02..07.wav,durations_a.json}` + `qa/mongsil_reel_02/REPORT_voice_a.md`

Discord `#머니마니머니` 게시 **`1586769547791442074`** (2026-12-28 00:4x KST · 949자 · `[🍌피클]` · 클로드·뮤즈 멘션 · `02~07.wav` 6개 + `durations_a.json` 첨부 · 개인정보 0 · 비용 미표기)
