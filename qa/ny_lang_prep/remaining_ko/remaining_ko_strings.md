# 📬 2027 신년 — 해외(JA/EN) 번역이 남은 한국어 원문 (클로드 질문 #4 답)

> 기준 라이브 실측 **2026-12-27 10:55:33 KST** · `delivery.py e2bef0ba3ae7c1e1e363657f6b2fb21b` · `app.py 39418ff9…` · `refund.html 5f0f7d45…` · **라이브 무변경 · 읽기 전용**

각 행의 `ko`를 그대로 JA/EN으로 옮기면 돼요. `{...}`는 코드가 채우는 값이에요. JSON 원본: `remaining_ko_strings.json`

## 1. 이메일 — 제목·본문·HTML (delivery.py build_message)

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `email.subject.newyear_990` | delivery._subject() | [팔자결] 2027 신년 풀이가 준비됐어요 | — | newyear_990 전용 제목 |
| `email.subject.topic_990` | delivery._subject() | [팔자결] {label} 핵심 한 장이 준비됐어요 | label | topic_990. {label}=주제 라벨(topic.labels 참고) |
| `email.subject.pdf` | delivery._subject() | [팔자결] {label} 리포트 PDF가 도착했어요 | label | topic_9900·topic_19800(PDF) |
| `email.label.newyear` | delivery._topic_label() | 2027 신년 | — | 메일 제목·본문의 {label} 값 (config.TOPICS에 없는 newyear 전용) |
| `email.label.love` | config.TOPICS[topic].label | 연애·결혼 | — | {label} 로 들어가는 주제 라벨 |
| `email.label.work` | config.TOPICS[topic].label | 일·이직 | — | {label} 로 들어가는 주제 라벨 |
| `email.label.baby` | config.TOPICS[topic].label | 임신·아기 | — | {label} 로 들어가는 주제 라벨 |
| `email.label.wealth` | config.TOPICS[topic].label | 재물·돈길 | — | {label} 로 들어가는 주제 라벨 |
| `email.label.relation` | config.TOPICS[topic].label | 인연·귀인 | — | {label} 로 들어가는 주제 라벨 |
| `email.from_name` | mailer.from_address() | 팔자결 | — | 보낸사람 표시 이름(현재 "팔자결 <ehdxo9518@gmail.com>"). JA/EN 표기 확정 필요(예: 팔자결 유지 / Paljagyeol) |
| `email.text.greet` | delivery.build_message() text | {greet}팔자결입니다. | greet | greet = "{name}님, " 또는 빈 값(이름 없을 때). JA さん/EN 이름 호칭 처리 필요 |
| `email.text.lead.screen` | delivery.build_message() text | 결제해 주신 {label} 핵심 풀이가 준비됐어요. 아래 링크에서 바로 보실 수 있어요. | label | 화면(screen) 상품 — 신년 결·990원 |
| `email.text.lead.pdf` | delivery.build_message() text | 결제해 주신 리포트를 만들어 PDF로 보내드려요. | — | PDF 상품 |
| `email.text.product` | delivery.build_message() text | ■ 상품: {product_name} | product_name |  |
| `email.text.amount` | delivery.build_message() text | ■ 금액: {amount:,}원 | amount | ⚠️ JA/EN는 금액을 ¥680 / $4.99 로 써야 해요(원 단위 표기는 한국어 전용) — 코드 분기 필요 |
| `email.text.body_kind.screen` | delivery.build_message() text | ■ 보기: 화면으로 바로 보기 | — |  |
| `email.text.screen.bullet1` | delivery.build_message() text | • 위 링크는 오늘부터 {days}일 동안 열려 있어요. | days |  |
| `email.text.screen.bullet2` | delivery.build_message() text | • 화면에서 바로 확인하시고, 기간 안에 저장하거나 캡처해 두시길 권해 드려요. | — |  |
| `email.text.link.now` | delivery.build_message() text | • 지금 보기: {screen_url} | screen_url |  |
| `email.text.link.report` | delivery.build_message() text | • 리포트 페이지: {report_url} | report_url |  |
| `email.text.body_kind.pdf` | delivery.build_message() text | ■ 첨부: PDF 파일 1부{pages_line} | pages_line | pages_line=" (N쪽)" 또는 빈 값 |
| `email.text.pdf.bullet1` | delivery.build_message() text | • 첨부된 PDF는 기간 제한 없이 소장하실 수 있어요. | — |  |
| `email.text.pdf.bullet2` | delivery.build_message() text | • 다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요. | days |  |
| `email.text.link.again` | delivery.build_message() text | • 다시 보기(기간 제한 없음): {report_url} | report_url | PDF 상품 전용 |
| `email.text.link.download` | delivery.build_message() text | • PDF 내려받기(재열람 {days}일): {download_url} | days,download_url | PDF 상품 전용 |
| `email.text.footer.disclaimer` | delivery.build_message() text | 건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요. | — |  |
| `email.text.footer.contact` | delivery.build_message() text | 문의: {contact} · 팔자결 | contact |  |
| `email.html.brand` | delivery.build_message() html | 팔자결 | — | 카드 상단 브랜드 |
| `email.html.greet` | delivery.build_message() html | {greet}팔자결입니다. | greet |  |
| `email.html.label.product` | delivery.build_message() html | 상품 | — | 금액 박스 라벨 |
| `email.html.label.amount` | delivery.build_message() html | 금액 | — | 금액 박스 라벨 (원 단위 표기 주의) |
| `email.html.btn.screen` | delivery.build_message() html | 결과 바로 보기 | — | 화면 상품 버튼 |
| `email.html.btn.pdf` | delivery.build_message() html | PDF 바로 내려받기 | — | PDF 상품 버튼 |
| `email.html.note.days` | delivery.build_message() html | 다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요. | days |  |
| `email.html.footer.disclaimer` | delivery.build_message() html | 건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요.<br> 문의: {contact} · 팔자결 | contact | HTML 안 두 줄(줄바꿈 <br>). 실제 템플릿은 {e(contact)} 이스케이프 |
| `email.product_name.newyear_990` | config.PRODUCTS.newyear_990.name | 2027 신년운세 (화면으로 보기) | — | 메일 ■상품 값. build_message에서 " (화면으로 보기)"를 떼고 표시 → "2027 신년운세" |

## 2. 만료 410 / 「지난 링크」 화면 (report_expired.html + app.py 인라인)

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `expired.title` | report_expired.html <title> | 팔자결 · 보관 기간 만료 | — |  |
| `expired.brand` | report_expired.html .brand | 팔자결 | — |  |
| `expired.h1` | report_expired.html <h1> | 보관 기간이 지나 삭제되었어요 | — |  |
| `expired.p1` | report_expired.html <p> | 이 주문의 다시 보기 링크는 결제일로부터 {retention_days}일 동안만 열려요. | retention_days | {{ retention_days }} = 30 |
| `expired.p1b` | report_expired.html <p> | 기간이 끝나면 입력값(생년월일·질문 등)과 PDF·화면 데이터를 지체 없이 삭제합니다. | — | 위 p1과 같은 문단(줄바꿈 <br>) |
| `expired.p2` | report_expired.html <p> | PDF로 내려받아 저장하셨다면 그 파일은 기간 제한 없이 소장하실 수 있어요. | — | 화면 상품(신년)에는 PDF가 없어 해당 없을 수 있음 — 문구 유지 여부 결정 필요 |
| `expired.contact` | report_expired.html <p> | 문의: {contact_email} | contact_email | 메일 링크(ehdxo9518@gmail.com) |
| `expired.btn.order` | report_expired.html .btn | 새로 주문하기 | — | checkout_ui=true일 때만 표시(기본 미표시) |
| `expired.api.REPORT_EXPIRED` | app.py REPORT_EXPIRED (API JSON message) | 보관 기간이 지나 삭제된 주문입니다. | — | GET /api/orders/<token>/screen·continue·report 등 410 응답 |
| `expired.api.REPORT_EXPIRED_alt` | app.py /api/latpeed/result | 보관 기간이 지난 주문입니다. | — | 같은 뜻의 별칭 1곳 |
| `expired.api.ORDER_REFUNDED` | app.py /api/orders/<token>/screen | 환불된 주문입니다. 화면 열람이 닫혔어요. | — | 410 ORDER_REFUNDED |
| `expired.api.ORDER_REFUNDED_2` | app.py /api/orders/<token>/continue | 환불된 주문입니다. | — | 410 ORDER_REFUNDED |
| `expired.html.refunded.screen` | app.py /report/<token>/screen (inline HTML, 410) | <h1>환불된 주문입니다</h1><p>환불이 완료되어 화면 열람이 닫혔어요.</p> | — | 인라인 HTML |
| `expired.html.pdf_expired` | app.py /report/<token>/pdf (inline HTML, 410) | <h1>보관 기간이 지나 삭제되었습니다</h1><p>재열람 보관 기간이 끝나 입력값과 PDF가 삭제되었어요. 문의: {contact}</p> | contact | 인라인 HTML(PDF 상품) |
| `expired.html.pdf_refunded` | app.py /report/<token>/pdf (inline HTML, 410) | <h1>환불된 주문입니다</h1><p>환불이 완료되어 PDF를 내려받을 수 없어요.</p> | — | 인라인 HTML(PDF 상품) |

## 3. 환불 안내 — refund.html 전체

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `refund.title` | refund.html <title> | 팔자결 환불 규정 | — |  |
| `refund.h1` | refund.html <h1> | 환불 규정 | — |  |
| `refund.back` | refund.html 상단 링크 | 팔자결로 돌아가기 | — |  |
| `refund.s1.h2` | refund.html <h2> | 받아 보기 전 | — |  |
| `refund.s1.p1` | refund.html <p> | 결제한 뒤 풀이를 열거나 PDF를 받기 전이라면 7일 안에 전액 환불해 드립니다. | — |  |
| `refund.s2.h2` | refund.html <h2> | 제공이 시작된 뒤 | — |  |
| `refund.s2.p1` | refund.html <p> | 바로 제공되는 디지털 상품이라, 풀이를 열거나 PDF를 내려받은 뒤에는 단순한 마음의 변화로는 환불되지 않습니다. 상품 화면에서 이 내용을 안내하고, 무료로 미리 볼 수 있게 했습니다. | — |  |
| `refund.s3.h2` | refund.html <h2> | 만들기에 실패했다면 | — |  |
| `refund.s3.p1` | refund.html <p> | 결제 후 풀이나 PDF가 만들어지지 않으면 다시 만들어 드리거나 전액 환불해 드립니다. 결제했는데 받지 못하셨거나 오류가 있다면 문의 메일(ehdxo9518@gmail.com)이나 전화(0508-4804-5681)로 알려 주세요. 확인한 뒤 지체 없이 처리해 드립니다. | — |  |
| `refund.s4.h2` | refund.html <h2> | 환불해 드리는 경우 | — |  |
| `refund.s4.p1` | refund.html <p> | 파일이 열리지 않거나 내용이 설명과 다르거나 입력한 정보와 다른 결과가 나왔다면, 받은 날부터 3개월 안, 알게 된 날부터 30일 안에 말씀해 주세요. 다시 만들어 드리거나 환불해 드립니다. | — |  |
| `refund.s5.h2` | refund.html <h2> | 생일을 잘못 넣었다면 | — |  |
| `refund.s5.p1` | refund.html <p> | 받기 전이라면 바로 고칠 수 있습니다. 받은 뒤라도 생년월일·시각·성별을 잘못 넣었다면 한 번은 무료로 다시 만들어 드립니다. 다른 사람의 사주로 바꾸는 것은 새 구매로 봅니다. | — |  |
| `refund.s6.h2` | refund.html <h2> | 오류나 중복 결제 | — |  |
| `refund.s6.p1` | refund.html <p> | 시스템 오류로 잘못 결제됐거나 두 번 결제됐다면 전액 환불해 드립니다. 같은 상품이 두 번 결제된 것을 확인하면 문의가 없어도 한 건을 먼저 취소해 드립니다. | — |  |
| `refund.s7.h2` | refund.html <h2> | 만 19세 미만이 결제했다면 | — |  |
| `refund.s7.p1` | refund.html <p> | 만 19세 미만이 법정대리인 동의 없이 결제한 경우 전액 환불해 드립니다. | — |  |
| `refund.s8.h2` | refund.html <h2> | 환불 시기와 방법 | — |  |
| `refund.s8.p1` | refund.html <p> | 환불 요청을 받은 날부터 3영업일 안에 결제한 수단으로 돌려드립니다. 카드·카카오페이·토스페이 모두 결제한 수단으로 취소합니다. 결제 수단에 따라 실제 반영까지 며칠 더 걸릴 수 있습니다. 늦어지면 법이 정한 지연이자를 더해 드립니다. 환불 신청은 아래 문의처로 보내 주세요. | — |  |
| `refund.s9.h2` | refund.html <h2> | 문의 연락처 | — |  |
| `refund.s9.p1` | refund.html <p> | 문의: ehdxo9518@gmail.com | — |  |
| `refund.s9.p2` | refund.html <p> | 전화: 0508-4804-5681 | — |  |
| `refund.s10.h2` | refund.html <h2> | 사업자 정보 | — |  |
| `refund.s10.li1` | refund.html <li> | 상호: 팔자결 · 대표자: 인형준 | — |  |
| `refund.s10.li2` | refund.html <li> | 사업자등록번호: 244-05-03811 | — |  |
| `refund.s10.li3` | refund.html <li> | 주소: 경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호(구갈동, 기흥역 파크푸르지오) | — |  |
| `refund.s10.li4` | refund.html <li> | 통신판매업 신고번호: 제2026-용인기흥-02112호 | — |  |
| `refund.s10.li5` | refund.html <li> | 호스팅: iwinv(스마일서브) | — |  |
| `refund.small` | refund.html <small> | 적용일: 2026년 12월 23일 개정 · 유료 상품 조항은 판매 시작일부터 적용 | — |  |
| `refund.link.terms` | refund.html 하단 링크 | 이용약관 | — |  |
| `refund.link.privacy` | refund.html 하단 링크 | 개인정보 처리방침 | — |  |

## 4. 유료 화면 래퍼 — newyear_screen.html (+ screen.html 포함분)

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `ny_screen.title` | newyear_screen.html <title> | 2027 신년 결 · 팔자결 | — |  |
| `ny_screen.h` | newyear_screen.html .scr-h b | 2027 신년 결 | — |  |
| `ny_screen.footer1` | newyear_screen.html .scr-f | 사주를 바탕으로 한 참고용 풀이예요. 풀이 글은 AI로 만들었어요. | — |  |
| `ny_screen.footer2` | newyear_screen.html .scr-f | 이 화면은 받은 링크로 {retention_days}일 동안 다시 볼 수 있어요. | retention_days |  |
| `ny_screen.name_suffix` | screen.html 1행 (include 앞 NAME 계산) | {{ order.customerName }}님 | order.customerName | JA: さん / EN: 이름만 또는 's reading' — 서버 템플릿 분기 필요 |
| `ny_screen.html_lang` | newyear_screen.html <html lang="ko"> | ko | — | lang="ja" / lang="en" 로 분기해야 함(화면 낭독·검색엔진) |

## 5. 재열람·404·보관중 주변 화면

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `report_404.title` | report_404.html <title> | 팔자결 · 찾을 수 없음 | — |  |
| `report_404.1` | report_404.html | 주문을 찾을 수 없어요 | — |  |
| `report_404.2` | report_404.html | 재열람 링크가 올바른지 확인해 주세요. {% if checkout_ui %}링크를 잃어버렸다면 주문번호·생년월일·결제수단으로 다시 찾기 {% endif %}문의: {{ contact_email\|default('ehdxo9518@gmail.com') }} | — |  |
| `report.html.all_visible` | report.html (재열람 페이지, 전체 가시 문구 790자) | 팔자결 · 주문 재열람 :root { --navy:#0b1026; --navy2:#141c3d; --gold:#e7c680; --gold2:#f4d58a; --ink:#f3ead7; --mut:#a9b4d6; --line:rgba(231,198,128,.28); --ok:#7fe0b0; --bad:#ff9c9c; } * { box-sizing: border-box; } body { margin:0; background: radial-gradient(120% 80% at 80% 0%, #1b2654 0%, #0b1026 55%, #070a18 100%); min-height:100vh; color:var(--ink); font:16px/1.7 "Pretendard Variable", Pretendard, "Noto Sans CJK KR", "Noto Sans KR", sans-serif; word-break: keep-all; overflow-wrap: break-word; } .wrap { max-width: 560px; margin: 0 auto; padding: 28px 16px 60px; } .brand { font-family:"Gowun Batang","Noto Serif CJK KR","Noto Serif KR",serif; font-weight:800; font-size:24px; color:var(--gold); letter-spacing:.04em; margin-bottom:4px; } .sub { color:var(--mut); font-size:14px; margin-bottom:20px; } .card { background:rgba(20,28,61,.78); border:1px solid var(--line); border-radius:16px; padding:20px 18px; margin-bottom:14px; } .row { display:flex; justify-content:space-between; gap:12px; padding:7px 0; border-bottom:1px dashed rgba(169,180,214,.16); font-size:14.5px; } .row:last-child { border-bottom:0; } .row .k { color:var(--mut); flex:0 0 auto; } .row .v { text-align:right; font-weight:600; } h1 { font-family:"Gowun Batang","Noto Serif CJK KR",serif; font-size:22px; margin:0 0 8px; line-height:1.4; } .status-title { display:flex; align-items:center; gap:8px; font-weight:800; font-size:18px; margin-bottom:6px; } .dot { width:10px; height:10px; border-radius:50%; background:var(--gold2); flex:0 0 auto; } .dot.ok { background:var(--ok); } .dot.bad { background:var(--bad); } .spin { width:16px; height:16px; border-radius:50%; border:2px solid rgba(244,213,138,.3); border-top-color:var(--gold2); animation:sp .9s linear infinite; flex:0 0 auto; } @keyframes sp { to { transform: rotate(360deg); } } .msg { color:#dfe4f3; font-size:15px; margin:4px 0 0; } .hint { color:var(--mut); font-size:13px; margin-top:8px; } /* 큰 주 버튼 2개: 저장/열람 + 링크 복사 */ .actions { display:grid; gap:10px; margin-top:14px; } .main { display:block; width:100%; text-align:center; padding:17px 16px; border-radius:14px; border:0; cursor:pointer; font-weight:800; font-size:18px; text-decoration:none; letter-spacing:.01em; } .main.gold { background:linear-gradient(135deg,#e7c680,#f4d58a); color:#1a1408; box-shadow:0 6px 18px rgba(231,198,128,.18); } .main.ghost { background:rgba(244,213,138,.1); color:var(--gold2); border:1px solid var(--line); } .main.ghost.solid { background:rgba(244,213,138,.16); font-size:16px; padding:14px 16px; } .main[hidden] { display:none; } .main:disabled { opacity:.5; cursor:not-allowed; } .copy-ok { color:var(--ok); font-size:13.5px; margin-top:8px; min-height:1.2em; text-align:center; } .err { color:var(--bad); font-size:13.5px; margin-top:8px; white-space:pre-wrap; } .meta { color:var(--mut); font-size:12.5px; margin-top:10px; line-height:1.6; } details { margin-top:10px; } summary { cursor:pointer; color:var(--gold2); font-size:14px; font-weight:700; } .fixgrid { display:grid; grid-template-columns: repeat(3, 1fr); gap:8px; margin-top:10px; } label.f { display:flex; flex-direction:column; gap:4px; font-size:12.5px; color:var(--mut); } input, select { font:inherit; font-size:14px; color:var(--ink); background:rgba(7,10,24,.6); border:1px solid var(--line); border-radius:8px; padding:8px 10px; min-width:0; } input[type=checkbox] { width:auto; } .ck { display:flex; align-items:center; gap:6px; margin-top:10px; font-size:13.5px; color:var(--mut); } .foot { color:#8d97b8; font-size:12px; margin-top:18px; line-height:1.7; } .badge { font-size:12px; border:1px solid var(--line); border-radius:20px; padding:1px 9px; color:var(--gold2); } 팔자결 주문 확인 · 유료 리포트 재열람 {…} 결제 금액 {…} 원 주문번호 {…} 결제수단 {…} 주문 시각 {…} 상태를 확인하고 있어요 PDF 저장 화면 열람하기 링크 복사 다시 만들기 환불 결과물이 준비되지 않으면 문의 주세요. 바로 전액 환불해 드려요. 환불 요청하기 환불 요청 결제를 취소하면 이 재열람 링크의 열람도 함께 닫혀요. 환불 열람·다운로드가 시작된 맞춤 리포트는 단순 변심 환불이 어려워요. (오류·누락 시 {…} ) 결과물이 준비되지 않았거나 오류·누락이 있다면 위 메일로 알려 주세요. 확인 후 전액 환불해 드려요. 생년월일을 잘못 넣었나요? · 무료 재생성 받기 전이거나 이름·생년월일·시각을 단순 오타 수준 으로 잘못 넣었을 때 1회 무료 로 다시 만들어 드려요. 다른 분의 사주로 바꾸려면 새로 구매해 주세요. 년 월 일 태어난 시각 태어난 시각을 몰라요 고친 정보로 무료 재생성 잠깐! 결제 완료 화면에서 링크 복사 로 이 주소를 꼭 저장해 두세요. 이메일로도 같은 링크를 보내 드려요. {% if retention_days > 0 %}다시 열어 보는 링크는 결제일로부터 {…} 일 동안만 열려요. 기간이 지나면 입력값과 PDF가 삭제돼요.{% else %}재열람 보관: 주문이 유지되는 동안 무기한.{% endif %} PDF로 내려받아 저장하면 기간 제한 없이 소장할 수 있어요. (990원·2,990원 화면 상품은 화면으로만 보여 드리고 PDF는 없어요.) {% if checkout_ui %}링크를 잃어버렸다면 주문번호·생년월일·결제수단 3가지로 다시 찾기 를 이용해 주세요. {% endif %} 팔자결 · 방향을 살피는 참고용 이야기이며, 건강·법·돈 결정은 전문가와 상의해 주세요. const TOKEN = {…} ; const CONTACT = {…} ; const RETENTION_DAYS = {…} ; const CHECKOUT_UI = {…} ; let state = {…} ; const $ = (id) => document.getElementById(id); const PAYLABEL = { card: '카드', kakaopay: '카카오페이', tosspay: '토스페이' }; const kst = (s) => { if (!s) return '-'; try { return new Date(s).toLocaleString('ko-KR', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' }); } catch (e) { return s; } }; let timer = null; function setTitle(text, cls, spin) { const el = $('stTitle'); el.innerHTML = ''; if (spin) { const s = document.createElement('span'); s.className = 'spin'; el.appendChild(s); } else { const d = document.createElement('span'); d.className = 'dot ' + (cls \|\| ''); el.appendChild(d); } el.appendChild(document.createTextNode(text)); } async function copyLink() { const url = state.reportUrl \|\| location.origin + '/report/' + TOKEN; let ok = false; try { if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(url); ok = true; } } catch (e) { ok = false; } if (!ok) { try { const ta = document.createElement('textarea'); ta.value = url; ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); ok = document.execCommand('copy'); document.body.removeChild(ta); } catch (e) { ok = false; } } $('copyOk').textContent = ok ? '링크를 복사했어요. 메신저나 메모에 붙여 두세요.' : '자동 복사가 안 됐어요. 주소창의 주소를 직접 복사해 주세요.'; setTimeout(() => { $('copyOk').textContent = ''; }, 4000); } function render() { const o = state; const isScreen = o.deliverableType === 'screen'; $('pname').textContent = o.productName; $('paymethod').textContent = PAYLABEL[o.payMethod] \|\| o.payMethod \|\| '-'; $('createdat').textContent = kst(o.createdAt); $('downloadBtn').hidden = true; $('screenBtn').hidden = true; $('copyBtn').hidden = true; $('retryBtn').hidden = true; $('errBox').hidden = true; $('metaBox').textContent = ''; $('refundCard').hidden = !o.canRefund; $('refundClosedCard').hidden = !(o.status === 'paid' && !o.canRefund); $('regenCard').hidden = !(o.status === 'paid' && o.regenRemaining > 0); $('regenLeft').textContent = o.regenRemaining > 0 ? '(' + o.regenRemaining + '회 남음)' : '(사용 완료)'; if (o.status === 'pending') { setTitle('결제를 기다리고 있어요', '', false); $('stMsg').textContent = '결제가 끝나면 이 화면에 결과물이 자동으로 나타나요.'; if (CHECKOUT_UI) { const a = document.createElement('a'); a.className = 'main gold'; a.href = '/checkout'; a.textContent = '결제 화면으로 돌아가기'; if (!$('goCheckout')) { a.id = 'goCheckout'; $('statusCard').appendChild(a); } else { $('goCheckout').hidden = false; } } schedulePoll(4000); return; } if ($('goCheckout')) $('goCheckout').hidden = true; if (o.status === 'failed') { setTitle('결제에 실패했어요', 'bad', false); $('stMsg').textContent = '결제가 완료되지 않아 결과물이 만들어지지 않았어요. 다시 결제해 주세요.'; if (CHECKOUT_UI) { const a = document.createElement('a'); a.className = 'main gold'; a.href = '/checkout'; a.textContent = '다시 결제하기'; if (!$('goCheckout')) { a.id = 'goCheckout'; $('statusCard').appendChild(a); } else { $('goCheckout').hidden = false; } } return; } if (o.status === 'cancelled') { setTitle('취소된 주문이에요', '', false); $('stMsg').textContent = '이 주문은 취소되었습니다. 새로 주문해 주세요.'; return; } if (o.status === 'refunded') { setTitle('환불이 완료됐어요', '', false); $('stMsg').textContent = '환불을 접수했어요. 결제 수단에 따라 실제 반영까지 며칠 걸릴 수 있어요. 환불된 주문의 다시 보기 링크는 더 이상 열 수 없어요.'; $('metaBox').textContent = '환불 시각 ' + kst(o.refundedAt); return; } // 2026-12-24 fin9 — 보류(pending_review): 확인이 끝날 때까지 PDF·화면 열기 버튼을 숨긴다 if (o.pendingReview) { setTitle('지금 한 권씩 확인 중입니다', '', false); $('stMsg').textContent = '지금은 리포트를 한 권씩 직접 확인하고 보내 드려요. 결제 뒤 바로 열리지 않고, 확인이 끝나면 이메일로 보내 드려요. 보내기 전에는 전액 환불돼요.'; $('metaBox').textContent = '문의: ' + CONTACT; return; } // paid — 990원 화면 제공 상품 (screen) if (isScreen) { if (o.screenStatus === 'ready') { setTitle('화면이 준비됐어요', 'ok', false); $('stMsg').textContent = '아래 버튼으로 화면을 여세요. 이 상품은 PDF를 만들지 않아요. 링크를 복사해 두면 기간 안에 다시 볼 수 있어요.'; const s = $('screenBtn'); s.href = '/report/' + encodeURIComponent(TOKEN) + '/screen'; s.hidden = false; $('copyBtn').hidden = false; $('metaBox').textContent = '화면 제공 · PDF 없음'; return; } if (o.screenStatus === 'failed') { setTitle('화면을 만들지 못했어요', 'bad', false); $('stMsg').textContent = '다시 해도 안 되면 문의 주세요. 바로 전액 환불해 드려요.'; $('retryBtn').hidden = false; $('metaBox').textContent = '문의: ' + CONTACT; return; } setTitle('화면을 준비하고 있어요', '', true); $('stMsg').textContent = '보통 15초 안쪽 걸려요. 이 화면은 자동으로 새로 고쳐져요.'; $('metaBox').textContent = ''; schedulePoll(1500); return; } // paid — PDF 상품 (9,900·19,800) if (o.pdfStatus === 'ready') { setTitle('PDF가 준비됐어요', 'ok', false); $('stMsg').textContent = '아래 큰 버튼으로 PDF를 저장하거나 링크를 복사해 두세요. PDF는 기간 제한 없이 보관하세요. 다시 보기 링크는 오늘부터 ' + RETENTION_DAYS + '일 열려요.'; const d = $('downloadBtn'); d.href = '/report/' + encodeURIComponent(TOKEN) + '/pdf'; d.hidden = false; $('copyBtn').hidden = false; const parts = []; if (o.pdfPages) parts.push(o.pdfPages + '쪽'); if (o.pdfBytes) parts.push((o.pdfBytes / 1048576).toFixed(2) + 'MB'); $('metaBox').textContent = parts.join(' · '); return; } if (o.pdfStatus === 'failed') { setTitle('PDF를 만들지 못했어요', 'bad', false); $('stMsg').textContent = '다시 해도 안 되면 문의 주세요. 바로 전액 환불해 드려요.'; $('retryBtn').hidden = false; $('metaBox').textContent = '문의: ' + CONTACT; return; } setTitle(o.pdfStatus === 'none' ? 'PDF 생성을 준비하고 있어요' : 'PDF를 만들고 있어요', '', true); $('stMsg').textContent = '보통 30초 안쪽 걸려요. 이 화면은 자동으로 새로 고쳐져요.'; $('metaBox').textContent = ''; schedulePoll(1500); } function schedulePoll(ms) { clearTimeout(timer); timer = setTimeout(poll, ms); } async function poll() { try { const r = await fetch('/api/orders/' + encodeURIComponent(TOKEN), { cache: 'no-store' }); if (r.ok) { const j = await r.json(); if (j.order) { state = j.order; } } } catch (e) { /* 네트워크 잠시 끊김 → 다음에 다시 */ } render(); } $('copyBtn').addEventListener('click', copyLink); $('retryBtn').addEventListener('click', async () => { $('retryBtn').disabled = true; try { const r = await fetch('/api/orders/' + encodeURIComponent(TOKEN) + '/retry', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }); const j = await r.json(); if (j.order) state = j.order; if (!r.ok && j.error) { $('errBox').hidden = false; $('errBox').textContent = j.error.message; } } catch (e) { $('errBox').hidden = false; $('errBox').textContent = '요청에 실패했어요. 잠시 후 다시 시도해 주세요.'; } $('retryBtn').disabled = false; render(); }); $('refundBtn').addEventListener('click', async () => { if (!confirm('환불을 요청할까요? 환불이 완료되면 결과물을 더는 볼 수 없어요.')) return; $('refundBtn').disabled = true; try { const reason = $('refundReason').value \|\| '고객 환불 요청'; const r = await fetch('/api/orders/' + encodeURIComponent(TOKEN) + '/refund', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ reason }) }); const j = await r.json(); if (j.order) state = j.order; if (!r.ok && j.error) { $('errBox').hidden = false; $('errBox').textContent = j.error.message; } } catch (e) { $('errBox').hidden = false; $('errBox').textContent = '환불 요청에 실패했어요.'; } $('refundBtn').disabled = false; render(); }); $('fixUnknown').addEventListener('change', () => { $('fixT').disabled = $('fixUnknown').checked; }); $('regenBtn').addEventListener('click', async () => { $('regenErr').hidden = true; const y = $('fixY').value, m = $('fixM').value, d = $('fixD').value; if (!y \|\| !m \|\| !d) { $('regenErr').hidden = false; $('regenErr').textContent = '고친 생년월일을 넣어 주세요.'; return; } $('regenBtn').disabled = true; try { const body = { reason: '생년월일 입력 오류 정정', corrected: { birth: { calendar: 'solar', y: Number(y), m: Number(m), d: Number(d), time: $('fixUnknown').checked ? null : ($('fixT').value \|\| null), unknownTime: $('fixUnknown').checked } } }; const r = await fetch('/api/orders/' + encodeURIComponent(TOKEN) + '/regenerate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); const j = await r.json(); if (j.order) state = j.order; if (!r.ok) { $('regenErr').hidden = false; $('regenErr').textContent = (j.error && j.error.message) \|\| '재생성 요청에 실패했어요.'; } } catch (e) { $('regenErr').hidden = false; $('regenErr').textContent = '재생성 요청에 실패했어요.'; } $('regenBtn').disabled = false; render(); }); render(); if (state.status === 'paid' && (['none', 'queued', 'processing'].includes(state.pdfStatus) \|\| ['none', 'queued', 'processing'].includes(state.screenStatus))) schedulePoll(1500); | — | 플레이스홀더 {…}는 동적 값 — 원문 HTML에서 위치 확인. 템플릿 전체 JA/EN판 필요 |
| `report_hold.all_visible` | report_hold.html (한 권씩 확인 중) | 팔자결 · 한 권씩 확인 중 body { margin:0; background:radial-gradient(120% 80% at 80% 0%,#1b2654 0%,#0b1026 55%,#070a18 100%); min-height:100vh; color:#f3ead7; font:16px/1.75 "Pretendard Variable",Pretendard,"Noto Sans CJK KR","Noto Sans KR",sans-serif; word-break:keep-all; -webkit-font-smoothing:antialiased; } .wrap { max-width:520px; margin:0 auto; padding:44px 18px 56px; text-align:center; } .brand { font-family:"Noto Serif KR","Noto Serif CJK KR",serif; font-weight:800; font-size:24px; color:#e7c680; letter-spacing:.04em; margin-bottom:24px; } h1 { font-family:"Noto Serif KR","Noto Serif CJK KR",serif; font-size:22px; margin:0 0 12px; line-height:1.45; color:#fff; } .notice { display:block; margin:0 auto 18px; padding:16px 14px; border:1px solid rgba(231,198,128,.34); border-radius:14px; background:rgba(231,198,128,.08); color:#f7e7c6; font-size:15px; line-height:1.7; font-weight:600; text-align:left; } p { color:#a9b4d6; font-size:14px; margin:0 0 12px; } .meta { margin-top:20px; padding-top:14px; border-top:1px dashed rgba(169,180,214,.22); font-size:12.5px; color:#8d97b8; line-height:1.7; } a.mail { color:#f4d58a; text-decoration:underline; text-underline-offset:2px; } a.btn { display:inline-block; margin-top:16px; padding:13px 22px; border-radius:12px; background:linear-gradient(135deg,#e7c680,#f4d58a); color:#1a1408; font-weight:800; text-decoration:none; font-size:15px; } .foot { margin-top:24px; font-size:11.5px; color:#6f655f; line-height:1.7; } 팔자결 지금 한 권씩 확인 중입니다 {…} 확인이 끝나면 적어 주신 이메일로 보내 드려요. 보내기 전에는 전액 환불하실 수 있어요. 문의: {…} 주문 상품: {…} 결제 금액: {…} 원 주문번호: {…} 첫 화면으로 가기 팔자결 · 대표 인형준 · 사업자등록번호 244-05-03811 통신판매업 신고번호 제2026-용인기흥-02112호 | — |  |

## 6. done.html — 결제 완료 안내(PayPal 캡처 후 착지)

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `done.all_visible` | done.html (결제 완료 안내 — PayPal 후 /done.html?provider=paypal&token=… 로 착지) | 결제가 완료됐어요! 결제해 주셔서 고맙습니다. 아래에서 풀이 번호로 결과를 확인하실 수 있어요. 지금 한 권씩 확인 중입니다 지금은 리포트를 한 권씩 직접 확인하고 보내 드려요. 결제 뒤 바로 열리지 않고, 확인이 끝나면 이메일로 보내 드려요. 보내기 전에는 전액 환불돼요. 내 결과 보기 풀이 번호 8자리 결과 확인하기 결과 열기 이메일로도 똑같이 보내 드렸어요! 풀이 번호를 잊으셨나요? 결제한 이메일함에서 ‘팔자결’을 검색하면 번호 없이 바로 열리는 결과지 링크가 나와요. 발송·열람이 시작된 맞춤 디지털 콘텐츠는 단순변심 환불이 어려워요. (오류·미발송 시 전액 환불) 보낸 사람: 팔자결 ( ehdxo9518@gmail.com ) 990원·2,990원 은 보통 1~3분 안에 도착해요. 10분이 지나도 안 오면 알려 주세요. 9,900원·19,800원 은 한 권씩 확인한 뒤 이메일로 보내 드려요. 다시 보기 링크는 30일 동안 열려요. 확인이 끝나면 이메일로 보내 드려요. 한 권씩 직접 확인한 뒤 보내 드려서 조금 더 걸려요. 다시 보기 링크는 30일 동안 열려요. 안 보이면 스팸함·프로모션함 도 한번 확인해 주세요. 알려 주실 곳 0508-4804-5681 ehdxo9518@gmail.com 확인이 끝나고도 안 오면 0508-4804-5681 ehdxo9518@gmail.com 으로 알려 주세요. 24시간 안에 못 받으셨다면 전액 환불해 드려요. 첫 화면으로 가기 이용약관 개인정보 처리방침 환불 규정 팔자결 · 대표 인형준 · 사업자등록번호 244-05-03811 통신판매업 신고번호 제2026-용인기흥-02112호 · 경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호(구갈동, 기흥역 파크푸르지오) 문의 ehdxo9518@gmail.com · 전화 0508-4804-5681 호스팅 iwinv(스마일서브) © 2026 팔자결. All rights reserved. | — | 전체 가시 문구. JA/EN판 필요(또는 lang 분기). ⚠️ 현재 문구는 래피드·풀이 번호 기준이라 PayPal 흐름과 맞는지 클로드 확인 필요 |

## 7. 기타 메모

| ID | 위치 | 한국어 원문 | 변수 | 비고 |
|---|---|---|---|---|
| `terms.privacy` | terms.html / privacy.html | (전체 한국어 — 이번 추출 범위 밖) | — | refund.html은 추출했지만 terms·privacy는 별도 번역 필요. 결제 전 고지 링크로 노출되므로 JA/EN 오픈 시 번역 필요 |
| `email.product_names` | config.PRODUCTS.*.name | 2027 신년운세 (화면으로 보기) / 핵심 한 장 (화면으로 보기) / 자세히 보기 (한 주제 · PDF 21~26쪽) / 한 주제 깊이 보기 (고민 3개 답 · PDF 25~36쪽) | — | 메일 ■상품·재열람 페이지에 노출. paypal_routes_stub.PRODUCT_NAMES에 JA/EN 초안 있음(2027年 新年の運勢 / 2027 New Year reading 등) |
