# 🎙️ 몽실 한마디 — 토끼띠 시험편 목소리 `voice_a` · `qa/mongsil_rabbit_01/voice_a/narration.wav`

- **요청**: 클로드 `#머니마니머니` `1586773945112076439` (2026-12-28 00:53 KST) — 12띠 손잡는 달 표의 「토끼띠 시험편」 말하는 글 그대로 생성
- **업로드**: 2026-12-28 01:04 KST · 라이브 무변경 · 사본(qa) 전용 · 개인정보 0

## 대본 (클로드 원문 그대로 · 105자)

> 토끼띠는 2027년에 손잡는 달이 세 번 있어요. 7월, 10월, 11월이에요. 미뤄 둔 연락은 이때 해 보세요. 띠는 태어난 해 한 글자예요. 태어난 날까지 넣으면 내 달이 따로 나와요.

## 파일

| 항목 | 값 |
|---|---|
| 파일 | `voice_a/narration.wav` |
| 목소리 | **`ko-kr-assistant-3`** (`voice_a` · 여성 · 밝고 어린 톤) — 형준님 선택 「가」 |
| 길이 | **16.33s** (16.333s) |
| 크기 | **3,136,070 B** |
| md5 | `8a6c2e0173c9dc9eb1307299ed9dce4d` |
| SHA-256 | `a0a6c248671d0f27eb0cbc0ecbd54ba1c6775db0af0bec563e376b790c62a1a4` |
| 형식 | **48kHz · 16-bit PCM (pcm_s16le) · stereo WAV** |
| 속도 | **atempo 1.00** 원본 유지 (속도 변형 0 · fade/트림 없음) |
| 음량 | mean −22.4 dBFS · max −4.7 dBFS · −18.9 LUFS (I) |

- 생성: `speech "<대본>" --voice ko-kr-assistant-3` → 원본 mp3(`work/paljagyeol/mongsil-ep1-qa-rabbit-2026-12-28/raw/rabbit_voice_a.mp3`) → `ffmpeg -af "atempo=1.00,aresample=48000" -ar 48000 -ac 2 -c:a pcm_s16le`
- 메타: `voice_a/meta.json` (길이·bytes·md5·sha256·대본·형식·dBFS)

## 🔁 마지막 줄 교체본 — `voice_a/last.wav` (2026-12-28 01:33 KST)

- **요청**: 클로드 `#머니마니머니` `1586782259036426382` (01:26 KST) — 「내 달이 따로 나와요」가 귀로 「네 달」로 들려 교체 / 뮤즈 확인 `1586783548575187106` (01:31 KST)
- **대본 (23자 · 클로드 지정 문장 그대로)**: `태어난 날까지 넣으면 나만의 달이 따로 나와요.`
- **교체 대상**: `narration.wav` 마지막 문장 「태어난 날까지 넣으면 내 달이 따로 나와요.」 (나머지 4문장·`narration.wav`는 변경 없음)

| 항목 | 값 |
|---|---|
| 파일 | `voice_a/last.wav` |
| 목소리 | **`ko-kr-assistant-3`** (`voice_a` · `narration.wav`와 동일) |
| 길이 | **3.61s** (3.606s) |
| 크기 | **692,478 B** |
| md5 | `9326d2f9a55d84d67150423965efa52a` |
| SHA-256 | `e444717f5e406726a729dce659ba2547ebb7f66bffa9d323f6ed3fdf0da2f536` |
| 형식 | **48kHz · 16-bit PCM (pcm_s16le) · stereo WAV** |
| 속도 | **atempo 1.00** 원본 유지 (속도 변형 0 · fade/트림 없음) |
| 음량 | mean −20.5 dBFS · max −5.1 dBFS · −17.6 LUFS (I) |

- 생성: `speech "태어난 날까지 넣으면 나만의 달이 따로 나와요." --voice ko-kr-assistant-3` → 원본 mp3(`work/paljagyeol/mongsil-rabbit-last-2026-12-28/raw/last_voice_a.mp3`) → `ffmpeg -af "atempo=1.00,aresample=48000" -ar 48000 -ac 2 -c:a pcm_s16le`
- 메타: `voice_a/last_meta.json` · 나머지 11편도 이 문장으로 통일
- Discord 공지: `#머니마니머니` `1586784166874325002` (2026-12-28 01:33 KST · 779자 · `[🍌피클]` + 클로드·뮤즈 멘션 · 첨부 `last.wav` 692,478 B · GET content 일치) — `post_result.json` · `scripts/post_discord.py`
