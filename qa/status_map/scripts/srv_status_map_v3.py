# -*- coding: utf-8 -*-
"""status_map v3 실서버 읽기 전용 검증 + 가상 인물 PDF 3부 렌더 (/tmp 만 사용 · 라이브·DB 변경 0).

서버 실행: /opt/paljagyeol/venv/bin/python -u /tmp/smv3/srv_status_map_v3.py
 - A) 라이브 topic_maker_v2.html(f9339de9) 을 실제 브라우저로 열어 5주제 #sta 옵션 == config statuses
      + 사이트 QST 28라벨(라이브 index.html 737d672d) → 패치(v3) 매핑이 전부 실옵션인지
 - B) 시험 문장 15개 = v2 6문장 + v3 신규 9문장 (패치 v3 · _order_from_draft 경로 포함 — 보류는 PermanentError 코드)
 - C) 가상 인물 PDF 3부(19,800): 연애 중(헤어질까 고민이에요) · 기혼(이혼할까 고민이에요) · 자연 기다림(배란일)
      → 표지(page 1)·4번째 목차(page 2 item 04)·6쪽 본문 제목 추출 → 상태 일치 로그
"""
import hashlib, json, os, pathlib, re, sys, time

for _line in pathlib.Path("/etc/paljagyeol/checkout-server.env").read_text(encoding="utf-8").splitlines():
    _line = _line.strip()
    if not _line or _line.startswith("#") or "=" not in _line:
        continue
    _k, _v = _line.split("=", 1); _v = _v.strip()
    if len(_v) >= 2 and _v[0] == _v[-1] == '"':
        _v = _v[1:-1]
    os.environ.setdefault(_k, _v)

sys.path.insert(0, "/opt/paljagyeol/checkout-server")   # 라이브 checkout (pdfgen 렌더 전용)
sys.path.insert(0, "/tmp/smv3/pkg")                      # 패치 v3 checkout_v3 (매핑·주문 경로)
from checkout import pdfgen, config  # noqa
from checkout_v3 import latpeed as lp, config as cfg3  # noqa
import fitz  # PyMuPDF
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("/tmp/smv3/out")
PDF = OUT / "pdf"
for d in (OUT, PDF):
    d.mkdir(parents=True, exist_ok=True)

TOPIC_MAKER = pathlib.Path(config.TOPIC_MAKER_PATH)
INDEX = pathlib.Path("/var/www/paljagyeol/index.html")
EXPECT_HTML_MD5 = "f9339de9e709ef672f918da33443e1b7"

res = {"at": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
       "html_md5": hashlib.md5(TOPIC_MAKER.read_bytes()).hexdigest(),
       "index_md5": hashlib.md5(INDEX.read_bytes()).hexdigest(),
       "latpeed_v3_md5": hashlib.md5(pathlib.Path(lp.__file__).read_bytes()).hexdigest(),
       "config_md5": hashlib.md5(pathlib.Path(cfg3.__file__).read_bytes()).hexdigest()}
assert res["html_md5"] == EXPECT_HTML_MD5
print("HTML", res["html_md5"], "INDEX", res["index_md5"], "V3", res["latpeed_v3_md5"], flush=True)

# ---------- A) 28 QST 라벨 (라이브 index.html 에서 읽기) ----------
html = INDEX.read_text(encoding="utf-8")
i = html.index("var QST={")
s = html[i:i + 6000]
qst = {}
for topic in ("love", "work", "baby", "wealth", "relation"):
    st = s[s.index(topic + ":{")::]
    st = st[st.index("st:[")::]
    st = st[:st.index("]}", st.index("st:["))]
    qst[topic] = re.findall(r't:"([^"]+)"', st)
total_labels = sum(len(v) for v in qst.values())
print("QST_LABELS", total_labels, {k: len(v) for k, v in qst.items()}, flush=True)

# ---------- 브라우저로 #sta 옵션 읽기 (라이브 topic_maker, 읽기 전용) ----------
sta_opts = {}
with sync_playwright() as p:
    browser = pdfgen._launch(p)
    try:
        page = browser.new_context(viewport={"width": 1200, "height": 1600}).new_page()
        page.set_default_timeout(45000)
        pdfgen._block_external(page)
        page.goto(TOPIC_MAKER.as_uri(), wait_until="domcontentloaded")
        page.wait_for_timeout(200)
        for topic in ("love", "work", "baby", "wealth", "relation"):
            page.click(f'button[data-t="{topic}"]')
            page.wait_for_timeout(120)
            opts = page.eval_on_selector_all("#sta option", "els=>els.map(e=>[e.value,e.textContent])")
            sta_opts[topic] = [t for _, t in opts]
    finally:
        try:
            browser.close()
        except Exception:
            pass

res["sta_options"] = sta_opts
sta_ok = all(sta_opts[t] == cfg3.TOPICS[t]["statuses"] for t in sta_opts)
print("STA_OPTIONS_EQ_CONFIG", sta_ok, flush=True)

rows28 = []
bad28 = []
for topic in ("love", "work", "baby", "wealth", "relation"):
    for label in qst[topic]:
        if label == "기타(직접 적기)":
            mapped = lp._status_label_for(topic, label)
            rows28.append({"topic": topic, "site": label, "mapped": mapped, "in_sta": mapped is None,
                           "note": "문장 없는 기타 → None(발송 보류)"})
            if mapped is not None:
                bad28.append((topic, label, mapped))
            continue
        mapped = lp._status_label_for(topic, label)
        ok = mapped in sta_opts[topic]
        rows28.append({"topic": topic, "site": label, "mapped": mapped, "in_sta": ok})
        if not ok:
            bad28.append((topic, label, mapped))
res["labels28"] = {"rows": rows28, "bad": bad28, "total": total_labels, "ok": not bad28}
print("LABELS28_OK", not bad28, bad28[:5], flush=True)

# ---------- B) 시험 문장 15개 (v2 6 + v3 신규 9) ----------
SENT = [
    # (문장, 주제, 사이트가 보내는 값) — v2 6문장
    ("남편과 헤어졌어요", "love", "기타 · 남편과 헤어졌어요"),
    ("곧 결혼해요", "love", "기타 · 곧 결혼해요"),
    ("썸 타는 중", "love", "기타 · 썸 타는 중"),
    ("첫째가 있고 둘째 생각 중", "baby", "첫째가 있고 둘째 생각 중"),
    ("육아휴직 중", "work", "기타 · 육아휴직 중"),
    ("그냥 궁금해서요", "love", "기타 · 그냥 궁금해서요"),
    # v3 신규 9문장 (클로드 1586359053330677831)
    ("임신했다가 유산했어요", "baby", "임신했다가 유산했어요"),
    ("임신 중단", "baby", "임신 중단"),
    ("아이를 보냈어요", "baby", "아이를 보냈어요"),
    ("출산했어요", "baby", "출산했어요"),
    ("출산한 지 두 달", "baby", "출산한 지 두 달"),
    ("배란일", "baby", "배란일"),
    ("약속을 자꾸 어겨요", "love", "기타 · 약속을 자꾸 어겨요"),
    ("헤어질까 고민이에요", "love", "기타 · 헤어질까 고민이에요"),
    ("이혼할까 고민이에요", "love", "기타 · 이혼할까 고민이에요"),
]
base = {"birth": {"y": 1995, "m": 8, "d": 30}, "lunar": False, "leap": False, "time": "09:00",
        "unknownTime": False, "city": "서울", "gender": "female", "name": "검증"}
pay = {"email": "qa@example.com", "name": "검증", "method": "card"}
sent_rows = []
for sent, topic, wire in SENT:
    label = lp._status_label_for(topic, wire)
    hold = lp._status_hold_code(topic, wire)
    d = dict(base, productId="topic_19800", topic=topic, worries=[])
    if topic == "baby":
        d["babyStatus"] = wire
    else:
        d["statusLabel"] = wire
    try:
        o = lp._order_from_draft(d, "TESTCODE", {"id": "evt-" + topic}, {}, "{}", {}, pay, 19800, "webhook")
        outcome = "발송 대기(주문 생성)"
        code = None
        got = o["status_label"]; note = o.get("status_note")
    except lp.PermanentError as e:
        outcome = "발송 보류(PermanentError 422)"; code = e.code; got = label; note = lp._status_note_for(topic, wire)
    sent_rows.append({"sentence": sent, "topic": topic, "wire_value": wire, "status_label": got,
                      "hold_code": hold, "outcome": outcome, "code": code, "note_saved": note,
                      "in_sta": (got in sta_opts[topic]) if got else None})
res["sentences"] = sent_rows
for r in sent_rows:
    print("SENT", r["sentence"], "|", r["topic"], "|", r["wire_value"], "→", r["status_label"], "|", r["outcome"], r["code"] or "", flush=True)

# ---------- C) PDF 3부 렌더 ----------
JOBS = [
    dict(key="dating", topic="love", site_label="기타(직접 적기)", wire="기타 · 헤어질까 고민이에요",
         P=dict(name="윤서아", y=1994, m=3, d=21, time="07:40", city="서울", gender="female"),
         qs=["헤어질까 고민이에요", "이 사람과 이어질까요?", "우리 사이는 어떻게 될까요?"]),
    dict(key="married", topic="love", site_label="기타(직접 적기)", wire="기타 · 이혼할까 고민이에요",
         P=dict(name="김다온", y=1993, m=5, d=12, time="08:20", city="서울", gender="female"),
         qs=["이혼할까 고민이에요", "부부 사이가 권태기인 것 같아요", "둘만의 시간은 어떻게 만들어요?"]),
    dict(key="baby_natural", topic="baby", site_label="기타(직접 적기)", wire="배란일",
         P=dict(name="한지우", y=1995, m=11, d=2, time="14:00", city="서울", gender="female"),
         qs=["배란일이에요", "아이 소식은 언제쯤 올까요?", "마음 편히 준비하려면"]),
]
books = {}
for J in JOBS:
    P = J["P"]
    status_label = lp._status_label_for(J["topic"], J["wire"])
    assert status_label in sta_opts[J["topic"]], (J["key"], status_label)
    birth = {"calendar": "solar", "y": P["y"], "m": P["m"], "d": P["d"], "time": P["time"],
             "unknownTime": not bool(P["time"]), "leap": False, "city": P["city"], "gender": P["gender"]}
    order = {"payment_id": "smv3-" + J["key"], "product_id": "topic_19800", "topic": J["topic"],
             "customer_name": P["name"], "birth_json": json.dumps(birth, ensure_ascii=False),
             "questions_json": json.dumps(J["qs"], ensure_ascii=False),
             "status_label": status_label, "_pdf_kind": "topic_19800"}
    pdf = PDF / f"status_map_v3_{J['key']}_{P['name']}_19800.pdf"
    t0 = time.time()
    rec = {"key": J["key"], "topic": J["topic"], "wire": J["wire"],
           "status_label": status_label, "sta_index": sta_opts[J["topic"]].index(status_label),
           "person": P, "questions": J["qs"]}
    try:
        r = pdfgen.render_topic(order, pdf)
        raw = pdf.read_bytes()
        doc = fitz.open(str(pdf))
        texts = [pg.get_text() for pg in doc]; doc.close()
        (OUT / f"status_map_v3_{J['key']}.txt").write_text("\n\f\n".join(texts), encoding="utf-8")
        gd = r.get("deep_guard") or {}
        tr = r.get("trimmed") or {}
        pc = (r.get("timings") or {}).get("phone_check") or {}
        cover = re.sub(r"\s+", " ", texts[0]).strip()
        m04 = re.search(r"\n0?4\n(.+?)\n(\d{1,2})쪽", "\n" + texts[1])
        toc04 = m04.group(1).strip() if m04 else None
        toc04_page = int(m04.group(2)) if m04 else None
        p6 = re.sub(r"\s+", " ", texts[5]).strip() if len(texts) > 5 else ""
        cover_name = None
        for nm in ("부부 이야기", "사랑 이야기", "연애 이야기", "재물 이야기", "인연·귀인", "일 이야기", "아이 이야기"):
            if nm in cover:
                cover_name = nm; break
        rec.update({
            "ok": True, "pages": r.get("pages"), "expected_pages": r.get("expected_pages"),
            "bytes": len(raw), "md5": hashlib.md5(raw).hexdigest(), "secs": round(time.time() - t0, 1),
            "over": gd.get("over"), "trimmed_over": tr.get("over") if tr else None,
            "phone_danger": pc.get("danger"), "luminosity": len(re.findall(rb"/S\s*/Luminosity", raw)),
            "page_errors": (r.get("page_errors") or [])[:2],
            "console_errors": [c for c in (r.get("console_errors") or []) if "Failed to load resource" not in c][:2],
            "cover_text": cover[:220], "cover_name": cover_name,
            "toc04": toc04, "toc04_page": toc04_page,
            "toc_first26": [ln.strip() for ln in texts[1].splitlines() if ln.strip()][:26],
            "p6_head": p6[:160],
            "toc_title_lines": [ln.strip() for ln in texts[1].splitlines() if ln.strip() and ("분위기" in ln or "쉬게" in ln or "그릇" in ln or "별" in ln or "둘" in ln or "아이" in ln or "만남" in ln or "인연" in ln)][:12],
        })
    except Exception as e:
        rec.update({"ok": False, "error": f"{type(e).__name__}: {e}"[:600]})
    books[J["key"]] = rec
    (OUT / "smv3_results.json").write_text(json.dumps({"meta": res, "books": books}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("BOOK", J["key"], json.dumps({k: rec.get(k) for k in ("ok", "status_label", "sta_index", "pages", "cover_name", "toc04", "toc04_page", "over", "phone_danger", "luminosity", "md5", "secs", "error")}, ensure_ascii=False), flush=True)

res["books"] = books
(OUT / "smv3_results.json").write_text(json.dumps({"meta": res, "books": books}, ensure_ascii=False, indent=1), encoding="utf-8")
print("DONE", flush=True)
