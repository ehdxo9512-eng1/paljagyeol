# 🌏 해외(JA/EN) 첫 화면 URL 구조 확정 제안 (사본 · 라이브 무변경)

> 2026-12-27 17:1x KST · 피클 · 근거: 라이브 읽기 전용 스냅샷(`qa/live_snapshot.json` 17:13 KST) · v6 사본(`overseas-server-v6-2026-12-27/out/checkout`) · JA/EN 빌드 v3.2(`build/v32_ja.html`·`v32_en.html`)
> 요청: 클로드 Discord `1586653840164261962` 「일본어, 영어 첫 화면이 들어갈 주소를 정해서 사본으로 주세요」 · 뮤즈 `1586655246061666412` 「주소 사본 오면 보조 검수」

## 결론 — 1안: **`/index.ja.html` · `/index.en.html`** (사이트 루트 파일)

| 언어 | 공개 URL | 서빙 파일 (nginx root `/var/www/paljagyeol`) | 서버 읽기 파일 (`SITE_INDEX_PATH` 기준) |
|---|---|---|---|
| ko | `https://paljagyeol.com/` (현행 그대로) | `index.html` · md5 `697f7486` | `/opt/paljagyeol/pages-repo/index.html` (`SITE_INDEX_PATH` 그대로) |
| ja | **`https://paljagyeol.com/index.ja.html`** | `index.ja.html` · v3.2 빌드 md5 `3810854e` · 1,114,529B | `/opt/paljagyeol/pages-repo/index.ja.html` (= `SITE_INDEX_PATH.parent / LANG_INDEX_FILE["ja"]`, **env 0**) |
| en | **`https://paljagyeol.com/index.en.html`** | `index.en.html` · v3.2 빌드 md5 `c7d550a9` · 1,098,864B | `/opt/paljagyeol/pages-repo/index.en.html` (= `SITE_INDEX_PATH.parent / LANG_INDEX_FILE["en"]`, **env 0**) |

→ **nginx 수정 0 · env(`SITE_INDEX_PATH_JA/EN`) 추가 0 · `config.py` 수정 0 · v6 템플릿 수정 0 · 빌드(상대경로) 수정 0** — 파일 2개를 두 폴더에 복사만 하면 기존 구조가 그대로 받는다.

## 1. 두 후보 비교 (기준별 · 실측)

| 기준 | **1안 `/index.ja.html` · `/index.en.html`** | 2안 `/ja/` · `/en/` |
|---|---|---|
| 기존 서버 (`SITE_INDEX_PATH`) | `SITE_INDEX_PATH=/opt/paljagyeol/pages-repo/index.html` → `site_index_path_for("ja")` 기본값이 `pages-repo/index.ja.html`. **env 없이 그대로** | `pages-repo/ja/index.html` 을 쓰려면 `SITE_INDEX_PATH_JA/EN` env 추가(라이브 env 변경) 또는 파일명·경로 불일치 |
| nginx (`try_files $uri $uri/ $uri.html =404;`) | `/index.ja.html` = `$uri` 파일 — **현재 설정 그대로 200**. 설정 0줄 변경 | 실제 폴더 `/var/www/paljagyeol/ja/index.html` 이 있으면 `$uri/` + `index index.html` 로 서빙 가능(nginx 수정 0). 단 아래 자산 문제를 먼저 해결해야 |
| `config.py` `LANG_INDEX_FILE` | `{"ja": "index.ja.html", "en": "index.en.html"}` **기본값과 100% 일치** | 기본값과 불일치 → env `SITE_INDEX_PATH_JA/EN` 로 덮어쓰기 필요 |
| PayPal return URL | `paypal_routes_stub.py` 기본값 `https://paljagyeol.com/done.html?paypal=1`(env `PAYPAL_RETURN_URL`) · `done.html` 루트 존재(`458afbb4`) → **구조 무관**. 언어 유지가 필요하면 `&lang=ja|en` 만 덧붙임 | 동일(구조 무관) |
| 캐시 | nginx 7일 정적 캐시 정규식은 `css|js|jpg|jpeg|png|gif|svg|webp|ico|woff2?` 뿐 — **`.html` 미포함**(ETag/Last-Modified 재검증). 두 안 동일 | 동일 (`.html` 미포함) |
| SEO | 고유 URL · canonical · hreflang(ko/ja/en/x-default) 모두 가능. `.html` 접미사는 순위에 영향 없음 | `/ja/` 주소가 더 짧고 `/ja/terms.html` 같은 언어별 하위 페이지로 확장하기 좋음 — **약간 우세** |
| 상대경로 자산 (빌드 그대로) | 빌드는 `img/…` `assets/…` `reviews_section.js` `mongsil_library.js` `privacy/terms/refund.html` 처럼 **전부 상대경로**(루트절대 참조 0). 루트 파일이면 **그대로 동작 — 빌드 수정 0** | `/ja/index.html` 에 두면 `img/…` → `/ja/img/…` **404**. `<base href="/">` 삽입 또는 경로 절대화(빌드 수정) 필요. pdfgen 이 같은 파일을 `file://` 로 열므로 base href 영향도 따로 확인 필요 |
| v6 템플릿 링크 | `report_hold.html` **44행** `https://paljagyeol.com/index.{{ lang }}.html` — **이미 일치, 수정 0** | 이 줄을 `https://paljagyeol.com/{{ lang }}/` 로 수정 필요 |
| 기존 `?lang=` 부트 | 라이브 `i18n/manifest.json` 은 ko live · en/ja `file:null`/`todo` — 잠들어 있고 `/index.ja.html` 과 충돌 없음 | `/i18n/` ≠ `/ja/` 충돌 없음 |

**1안을 고른 이유**: 기존 서버·nginx·`config.py`·v6 템플릿·빌드가 전부 `index.<lang>.html` 전제로 이미 맞춰져 있다(5개 기준 무수정). SEO만 2안이 약간 낫지만, 고유 URL + canonical + hreflang 만 넣으면 검색엔진 처리 차이는 없다. 나중에 `/ja/` 로 바꾸고 싶으면 **`location = /ja/ { return 301 https://paljagyeol.com/index.ja.html; }`** 한 줄(또는 반대 방향)로 언제든 옮길 수 있게 지금 1안으로 확정한다.

## 2. 정적 진입 경로 안내표 (v6 사본 기준)

| | ko (현행 라이브) | ja | en |
|---|---|---|---|
| 공개 URL | `https://paljagyeol.com/` | `https://paljagyeol.com/index.ja.html` | `https://paljagyeol.com/index.en.html` |
| nginx root 파일 | `/var/www/paljagyeol/index.html` | `/var/www/paljagyeol/index.ja.html` | `/var/www/paljagyeol/index.en.html` |
| 서버(`pdfgen._screen_newyear`) 읽기 | `/opt/paljagyeol/pages-repo/index.html` | `/opt/paljagyeol/pages-repo/index.ja.html` | `/opt/paljagyeol/pages-repo/index.en.html` |
| config | `SITE_INDEX_PATH` (env) | `site_index_path_for("ja")` → `SITE_INDEX_PATH.parent/LANG_INDEX_FILE["ja"]` | `site_index_path_for("en")` → 같은 규칙 |
| env 추가 | — | **없음** (`SITE_INDEX_PATH_JA` 비워 둠) | **없음** (`SITE_INDEX_PATH_EN` 비워 둠) |
| nginx 처리 | `index index.html` | `location / → try_files $uri` | `location / → try_files $uri` |
| md5 · 크기 | `697f7486` · 1,097,347B (라이브) | 빌드 `3810854e` · 1,114,529B | 빌드 `c7d550a9` · 1,098,864B |
| 연결 링크(템플릿) | `report_hold.html` 87행 `https://paljagyeol.com/` | `report_hold.html` 44행 `…/index.ja.html` ✅ 일치 | `report_hold.html` 44행 `…/index.en.html` ✅ 일치 |
| PayPal return | `done.html?paypal=1` | 기본값 그대로 또는 `done.html?paypal=1&lang=ja` | 기본값 그대로 또는 `…&lang=en` |
| 파일 권한(현행 패턴) | www `root:www-data 644` · pages-repo `root:root 644` | 같게 | 같게 |
| 사본 위치 | — | `out/site_urls/index.ja.html` | `out/site_urls/index.en.html` |

- 사본 = v3.2 빌드 그대로(0바이트 동일 · 헤드 교체 전). `out/site_urls/index.ja.html` md5 `3810854e` · `index.en.html` md5 `c7d550a9`.
- `/index.ja` (확장자 없이) 도 nginx `$uri.html` 로 같은 내용이 열림 → canonical(아래 §3)이 `/index.ja.html` 로 합친다.
- 두 폴더(`/var/www/paljagyeol` = 서빙, `/opt/paljagyeol/pages-repo` = `SITE_INDEX_PATH`·깃허브 pages-repo)에 **같은 파일을 복사**하는 것은 현재 `index.html` 배포 방식(묶음 v3 배포 14:17)과 동일하다.

## 3. 공개 전 반드시 할 것 — JA/EN 빌드 헤드가 아직 한국어 (두 안 공통)

v3.2 빌드(ja `3810854e` · en `c7d550a9`)는 **본문만 번역**되어 있고 `<head>`·공유 문구는 KO 라이브 그대로다. 그대로 올리면 JA/EN 페이지가 `lang=ko` · KO 제목 · canonical `https://paljagyeol.com/` 로 색인된다.

| 위치 | 현재 빌드 (KO) | JA 제안 | EN 제안 |
|---|---|---|---|
| `<html lang>` | `ko` | `ja` | `en` |
| `<title>` | `팔자결, 그림으로 보는 사주의 결` | `Paljagyeol（팔자결）｜八つの文字で読む四柱推命` | `Paljagyeol — Four Pillars (BaZi) readings in your own words` |
| `meta description` | `오늘의 운세는 무료, 2027년 내 운이 열리는 달은 언제?` | `今日の運勢は無料。2027年、運が開ける月はいつ？` | `Today's fortune is free. When does your luck open in 2027?` |
| `link rel=canonical` | `https://paljagyeol.com/` | `https://paljagyeol.com/index.ja.html` | `https://paljagyeol.com/index.en.html` |
| `og:url` | `https://paljagyeol.com/` | `https://paljagyeol.com/index.ja.html` | `https://paljagyeol.com/index.en.html` |
| `og:title` · `og:description` · `twitter:title` · `twitter:description` | KO 그대로 | 위 title·description 과 같은 값 | 위 title·description 과 같은 값 |

- 제안 값의 출처: `i18n-v3-2026-12-27/CHANGELOG_V3.md` §5 검수표(v3 프로토타입에서 이미 `html lang`/`title` JA·EN 확인) · `i18n-plan-2026-12-27/I18N_PLAN.md` §3.2. **문안 확정은 클로드 감수 후.**
- 헤드 밖 한국어 잔여 1곳: `navigator.share({title:"팔자결", text:"팔자결에서 내 사주 무료 풀이를 봤어요"})` → JA/EN 공유 문구로 교체 필요(빌드에 1회).
- hreflang 3줄 + x-default (세 페이지 `<head>` 에 같은 세트 · 1안 URL 기준):
  ```html
  <link rel="alternate" hreflang="ko" href="https://paljagyeol.com/">
  <link rel="alternate" hreflang="ja" href="https://paljagyeol.com/index.ja.html">
  <link rel="alternate" hreflang="en" href="https://paljagyeol.com/index.en.html">
  <link rel="alternate" hreflang="x-default" href="https://paljagyeol.com/">
  ```
  라이브 `index.html` 헤드에도 이 세트를 추가해야 한다(현재 hreflang 0).
- `sitemap.xml`(현재 KO 4 URL · hreflang 0) 에 `index.ja.html` · `index.en.html` 추가 + `xhtml:link hreflang`. `robots.txt` 는 그대로(`Sitemap: https://paljagyeol.com/sitemap.xml`).
- 자동 언어 리다이렉트 금지(구글 권고) — `navigator.language` 는 배너로만.

## 4. 배포 순서 (사본 → 형준님/클로드 확인 → 라이브 · 지금은 실행 안 함)

1. v3.2 빌드에 §3(head · hreflang · 공유 문구) 반영 → `index.ja.html` · `index.en.html` 확정(md5 기록 · 클로드 감수).
2. `/var/www/paljagyeol/index.ja.html` · `index.en.html` 업로드 (`root:www-data 644`).
3. `/opt/paljagyeol/pages-repo/index.ja.html` · `index.en.html` 업로드 (`root:root 644` — 현행 pages-repo/index.html 권한과 같게).
4. nginx 재시작·reload **불필요**(정적 파일) · 서버 재시작 불필요 · env 변경 없음.
5. `sitemap.xml` 갱신 + 라이브 `index.html` 헤드에 hreflang 3줄 추가(같은 배포에 묶음).
6. 확인: `GET https://paljagyeol.com/index.ja.html` 200 · 본문 `lang=ja` · 자산 200(콘솔 에러 0) · `GET /index.en.html` 200 · KO `/` 0바이트 동일.

## 5. 2안(`/ja/` · `/en/`)을 고른다면 (추가 작업 5개)

1. 빌드 HTML 에 `<base href="/">` 삽입(또는 모든 상대경로 절대화) — 상대 자산이 `/ja/` 에서 404 나지 않게.
2. `/var/www/paljagyeol/ja/index.html` · `/en/index.html` + `/opt/paljagyeol/pages-repo/ja/index.html` · `/en/index.html`.
3. 라이브 env 에 `SITE_INDEX_PATH_JA=/opt/paljagyeol/pages-repo/ja/index.html` · `SITE_INDEX_PATH_EN=…` 추가(서버 재시작 필요).
4. `report_hold.html` 44행 링크를 `https://paljagyeol.com/{{ lang }}/` 로 변경.
5. `pdfgen._screen_newyear` 가 같은 파일을 `file://` 로 열 때 `<base href="/">` 영향(자산 로드)을 사본으로 확인.
   - canonical·hreflang·sitemap 은 1안과 같은 방식으로 `/ja/` · `/en/` URL 에 맞춰.

## 6. 근거 파일

- `qa/live_snapshot.json` — 라이브 스냅샷(17:13 KST: nginx 설정 · 사이트 루트 목록 · env 선별값 · index head · robots · sitemap · i18n manifest · checkout 27파일 md5)
- `qa/i18n_urls_checks.json` — 위 사실 16개 자동 체크(16/16 PASS)
- `qa/entry_paths.json` — 정적 진입 경로 안내표 데이터(기계 판독용)
- `docs/live_nginx_paljagyeol.conf.txt` — 라이브 nginx 사이트 설정 사본(md5 `46774f29`)
- `out/site_urls/index.ja.html` · `index.en.html` — v3.2 빌드 사본(헤드 교체 전)
