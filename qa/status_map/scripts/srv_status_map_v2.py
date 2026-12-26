# -*- coding: utf-8 -*-
"""status_map v2 실서버 읽기 전용 검증 + 가상 인물 PDF 4부 렌더 (/tmp 만 사용 · 라이브·DB 변경 0).

서버 실행: /opt/paljagyeol/venv/bin/python -u /tmp/smv2/srv_status_map_v2.py
 - A) 라이브 topic_maker_v2.html(f9339de9) 을 실제 브라우저로 열어 5주제 #sta 옵션 == config statuses
      + 사이트 QST 28라벨(라이브 index.html 737d672d) → 패치(v2) 매핑이 전부 실옵션인지
 - B) 시험 6문장 결과 (패치 v2 · _order_from_draft 경로 포함 — 미인식은 PermanentError 코드)
 - C) 가상 인물 PDF 4부(19,800): 기혼(love) · 이별(love) · 구직 중(wealth) · 내 일을 해요(wealth)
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
sys.path.insert(0, "/tmp/smv2/pkg")                     # 패치 v2 checkout_v2 (매핑·주문 경로)
from checkout import pdfgen, config  # noqa
from checkout_v2 import latpeed as lp, config as cfg2  # noqa
import fitz  # PyMuPDF
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("/tmp/smv2/out")
PDF = OUT / "pdf"
for d in (OUT, PDF):
    d.mkdir(parents=True, exist_ok=True)

TOPIC_MAKER = pathlib.Path(config.TOPIC_MAKER_PATH)
INDEX = pathlib.Path("/var/www/paljagyeol/index.html")
EXPECT_HTML_MD5 = "f9339de9e709ef672f918da33443e1b7"

res = {"at": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
       "html_md5": hashlib.md5(TOPIC_MAKER.read_bytes()).hexdigest(),
       "index_md5": hashlib.md5(INDEX.read_bytes()).hexdigest(),
       "latpeed_v2_md5": hashlib.md5(pathlib.Path(lp.__file__).read_bytes()).hexdigest(),
       "config_md5": hashlib.md5(pathlib.Path(cfg2.__file__).read_bytes()).hexdigest()}
assert res["html_md5"] == EXPECT_HTML_MD5
print("HTML", res["html_md5"], "INDEX", res["index_md5"], "V2", res["latpeed_v2_md5"], flush=True)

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
sta_ok = all(sta_opts[t] == cfg2.TOPICS[t]["statuses"] for t in sta_opts)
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

# ---------- B) 시험 6문장 ----------
six = [
    ("남편과 헤어졌어요", "love", "기타 · 남편과 헤어졌어요"),
    ("곧 결혼해요", "love", "기타 · 곧 결혼해요"),
    ("썸 타는 중", "love", "기타 · 썸 타는 중"),
    ("첫째가 있고 둘째 생각 중", "baby", "첫째가 있고 둘째 생각 중"),
    ("육아휴직 중", "work", "기타 · 육아휴직 중"),
    ("그냥 궁금해서요", "love", "기타 · 그냥 궁금해서요"),
]
base = {"birth": {"y": 1995, "m": 8, "d": 30}, "lunar": False, "leap": False, "time": "09:00",
        "unknownTime": False, "city": "서울", "gender": "female", "name": "검증"}
pay = {"email": "qa@example.com", "name": "검증", "method": "card"}
six_rows = []
for sent, topic, wire in six:
    label = lp._status_label_for(topic, wire)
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
    six_rows.append({"sentence": sent, "topic": topic, "wire_value": wire, "status_label": got,
                     "outcome": outcome, "code": code, "note_saved": note,
                     "in_sta": (got in sta_opts[topic]) if got else None})
res["six"] = six_rows
for r in six_rows:
    print("SIX", r["sentence"], "|", r["topic"], "|", r["wire_value"], "→", r["status_label"], "|", r["outcome"], r["code"] or "", flush=True)

# ---------- C) PDF 4부 렌더 ----------
JOBS = [
    dict(key="married", topic="love", site_label="기혼", wire="기혼",
         P=dict(name="김다온", y=1993, m=5, d=12, time="08:20", city="서울", gender="female"),
         qs=["남편과 대화가 줄었어요", "부부 사이가 권태기인 것 같아요", "둘만의 시간은 어떻게 만들어요?"],
         expect_cover="부부 이야기", expect_toc04="우리 둘의 분위기", expect_cover_sub="두 사람의 때와 마음을, 사주 근거와 함께"),
    dict(key="breakup", topic="love", site_label="이별·재회", wire="이별·재회",
         P=dict(name="이하람", y=1996, m=2, d=18, time="22:10", city="부산", gender="female"),
         qs=["헤어진 사람이 자꾸 생각나요", "다시 연락해도 될까요?", "재회할 수 있을까요?"],
         expect_cover=None, expect_toc04=None, expect_cover_sub=None),
    dict(key="jobseeking", topic="wealth", site_label="지금은 쉬고 있어요·구직 중이에요", wire="지금은 쉬고 있어요·구직 중이에요",
         P=dict(name="박서율", y=1998, m=9, d=3, time="13:40", city="대전", gender="male"),
         qs=["지금 바로 취업해야 할까요?", "어떤 일이 저에게 맞을까요?", "돈은 언제부터 들어올까요?"],
         expect_cover=None, expect_toc04=None, expect_cover_sub=None),
    dict(key="mywork", topic="wealth", site_label="내 일을 해요(사업·프리랜서)", wire="내 일을 해요(사업·프리랜서)",
         P=dict(name="최한결", y=1988, m=11, d=27, time=None, city="서울", gender="male"),
         qs=["가게를 더 키워도 될까요?", "동업해도 괜찮을까요?", "올해 돈이 모일까요?"],
         expect_cover=None, expect_toc04=None, expect_cover_sub=None),
]
books = {}
for J in JOBS:
    P = J["P"]
    status_label = lp._status_label_for(J["topic"], J["wire"])   # 패치 v2 가 사이트 라벨 → #sta 라벨
    assert status_label in sta_opts[J["topic"]], (J["key"], status_label)
    birth = {"calendar": "solar", "y": P["y"], "m": P["m"], "d": P["d"], "time": P["time"],
             "unknownTime": not bool(P["time"]), "leap": False, "city": P["city"], "gender": P["gender"]}
    order = {"payment_id": "smv2-" + J["key"], "product_id": "topic_19800", "topic": J["topic"],
             "customer_name": P["name"], "birth_json": json.dumps(birth, ensure_ascii=False),
             "questions_json": json.dumps(J["qs"], ensure_ascii=False),
             "status_label": status_label, "_pdf_kind": "topic_19800"}
    pdf = PDF / f"status_map_v2_{J['key']}_{P['name']}_19800.pdf"
    t0 = time.time()
    rec = {"key": J["key"], "topic": J["topic"], "site_label": J["site_label"], "wire": J["wire"],
           "status_label": status_label, "sta_index": sta_opts[J["topic"]].index(status_label),
           "person": P, "questions": J["qs"]}
    try:
        r = pdfgen.render_topic(order, pdf)
        raw = pdf.read_bytes()
        doc = fitz.open(str(pdf))
        texts = [pg.get_text() for pg in doc]; doc.close()
        (OUT / f"status_map_v2_{J['key']}.txt").write_text("\n\f\n".join(texts), encoding="utf-8")
        gd = r.get("deep_guard") or {}
        tr = r.get("trimmed") or {}
        pc = (r.get("timings") or {}).get("phone_check") or {}
        cover = re.sub(r"\s+", " ", texts[0]).strip()
        toc = re.sub(r"[ \t]+", " ", texts[1])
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
            "cover_sub": ("두 사람의 때와 마음을, 사주 근거와 함께" if "두 사람의 때와 마음을" in cover else
                          ("인연의 때와 사람을, 사주 근거와 함께" if "인연의 때와 사람을" in cover else
                           ("내 돈의 그릇과 길, 열두 달의 흐름을 사주 근거와 함께" if "내 돈의 그릇과 길" in cover else None))),
            "toc04": toc04, "toc04_page": toc04_page,
            "toc_first6": [ln.strip() for ln in texts[1].splitlines() if ln.strip()][:26],
            "p6_head": p6[:160],
            "toc_title_lines": [ln.strip() for ln in texts[1].splitlines() if ln.strip() and ("분위기" in ln or "쉬게" in ln or "그릇" in ln or "들어오는" in ln or "새는" in ln or "인연의" in ln or "둘" in ln or "돈" in ln)][:12],
        })
        # 기대값 비교 (love 2부는 지금 확정, wealth 2부는 렌더 결과로 확정해 보고)
        if J["expect_cover"]:
            rec["cover_match"] = (rec["cover_name"] == J["expect_cover"] and rec["cover_sub"] == J["expect_cover_sub"])
        if J["expect_toc04"]:
            rec["toc04_match"] = (rec["toc04"] == J["expect_toc04"])
    except Exception as e:
        rec.update({"ok": False, "error": f"{type(e).__name__}: {e}"[:600]})
    books[J["key"]] = rec
    (OUT / "smv2_results.json").write_text(json.dumps({"meta": res, "books": books}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("BOOK", J["key"], json.dumps({k: rec.get(k) for k in ("ok", "status_label", "sta_index", "pages", "cover_name", "cover_sub", "toc04", "toc04_page", "over", "phone_danger", "luminosity", "md5", "secs", "error")}, ensure_ascii=False), flush=True)

res["books"] = books
(OUT / "smv2_results.json").write_text(json.dumps({"meta": res, "books": books}, ensure_ascii=False, indent=1), encoding="utf-8")
print("DONE", flush=True)
