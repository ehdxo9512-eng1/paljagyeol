-- ============================================================================
-- 팔자결 실제 후기 (reviews) — v1.1 · 2026-12-26 (20:06 클로드·뮤즈 검수 반영)
-- ⚠ 라이브 checkout.db 무변경: 이 파일은 로컬 사본입니다. 클로드 검수 + 형준님 승인 뒤에만 적용.
--
-- 원칙
--   · 가짜 후기 0 — 실제 결제 완료 주문(orders.status='paid')이 확인된 후기만 저장한다.
--   · 주문 1건당 후기 1개 — order_token_hash UNIQUE.
--   · 개인정보 원문 없음 — 이름은 마스킹(nickname), IP는 해시(ip_hash)만 저장.
--   · 공개는 is_visible=1 만 — 작성 직후 0(검수 대기), 관리자가 승인·숨김(욕설·광고·개인정보만).
--   · 별점이 낮다는 이유로는 숨기지 않는다.
--   · 일주(ilju)·띠(zodiac)는 공개하지 않고 저장하지도 않는다 — 이름+일주+주제+날짜 조합으로
--     개인을 특정할 수 있어 20:06 검수로 제거(기존 컬럼은 호환용으로 빈 값 ''만 둔다).
--   · 임신·아기(baby) 후기는 공개 응답에서 주제 라벨을 붙이지 않는다(민감정보 보호).
--   · 가격·금액은 후기에 저장하지도 표시하지도 않는다.
-- ============================================================================

CREATE TABLE IF NOT EXISTS reviews (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at       TEXT    NOT NULL,                 -- ISO8601 UTC (예: 2026-12-26T03:20:00+00:00)
    updated_at       TEXT    NOT NULL,
    order_token_hash TEXT    NOT NULL UNIQUE,          -- sha256(order_token)[:16] — 주문 1건당 후기 1개
    topic            TEXT    NOT NULL DEFAULT 'other', -- newyear|love|wealth|relation|work|baby|today|other
    rating           INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    body             TEXT    NOT NULL,                 -- 평문(태그 제거) 10~300자
    nickname         TEXT    NOT NULL,                 -- 마스킹된 표시 이름 (홍*동, 빈 값 → 익명)
    ilju             TEXT    NOT NULL DEFAULT '',      -- 미사용 — 20:06 검수로 공개·저장 중단(항상 '')
    zodiac           TEXT    NOT NULL DEFAULT '',      -- 미사용 — 20:06 검수로 공개·저장 중단(항상 '')
    verified         INTEGER NOT NULL DEFAULT 1,       -- 1 = 결제 주문 확인됨
    is_visible       INTEGER NOT NULL DEFAULT 0,       -- 1 = 사이트 공개, 0 = 검수 대기/숨김
    visible_at       TEXT,                             -- 공개로 바뀐 시각
    ip_hash          TEXT,                             -- sha256('reviews:' + ip)[:16]
    deleted_at       TEXT                              -- 소프트 삭제(화면·목록에서 제외)
);

-- 공개 목록: is_visible=1 AND deleted_at IS NULL 최신순
CREATE INDEX IF NOT EXISTS idx_reviews_public
    ON reviews(is_visible, deleted_at, created_at DESC, id DESC);
