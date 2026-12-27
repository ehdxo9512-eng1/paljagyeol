# 2027 신년 결 — 무료 화면 + 유료 PDF(+공용 UI) 번역용 문자열 (JA/EN 착수용)

- 기준 라이브: `index.html` **a03f802e** · `newyear_report.html` **69ec1153** · `newyear_screen.html` **6f8e8414**
- 전체 추출은 `newyear_strings.json` (ID 1276개 · 고유 문구 1162개). 이 문서는 **무료 화면 + 유료 PDF + 유료 화면 래퍼 + 공용 UI** 251개 ID만 모았습니다.
- `surface`: `free`=결제 전만 · `free+paid`=무료·유료 모두 · `paid_pdf`=PDF 고정 글 · `paid_web`=유료 화면 래퍼 · `shared`=공용 UI(시각 고르기·생년월일 검증·결제 안내)
- `i18n_v3` 열: 이미 `i18n-v3` 사전(`proto_dict_v3.T`)에 번역이 있는 문구 (JA / EN)

## 1. 무료 화면 — 입구(홈·인기·오늘/꿈 CTA)와 신년 오버레이 입력 — 66개

| ID | 한국어 | i18n_v3 (JA / EN) | 위치 |
|---|---|---|---|
| `entry.home.gqnew.aria` | 2027 신년 결 · 2,990원 | 2027 新年の運勢・¥680 / 2027 New Year reading · $4.99 | index.html L3398 button.gqnew aria-label |
| `entry.home.gqnew.kicker` | 신년운세 | 新年運勢 / New Year | index.html L3398 button.gqnew .gqr1 |
| `entry.home.gqnew.price` | 2,990원 | ¥680 / $4.99 | index.html L3398 button.gqnew .gqprice |
| `entry.home.gqnew.year` | 2027 |  | index.html L3398 button.gqnew .gqyr |
| `entry.home.gqnew.title` |  신년 결 |  | index.html L3398 button.gqnew b (앞 span 2027과 결합 → "2027 신년 결") |
| `entry.home.gqnew.sub` | 커피 한 잔 값으로 보는 2027 나의 운세 ❤️ | コーヒー一杯分で見る、2027年のわたしの運勢 ❤️ / Your 2027 fortune for the price of a cup of coffee ❤️ | index.html L3398 button.gqnew .gqs |
| `entry.today.cta.h` | 내일과 2027년은 어떻게 흐를까요 |  | index.html L5392 td-cta h4 |
| `entry.today.cta.p` | 2027 신년운세에서 한 해 흐름과 비교적 밝게 잡히는 달을 이어 볼 수 있어요. 오늘의 결을 내 여덟 글자 전체로도 풀어 드려요. |  | index.html L5392 td-cta p |
| `entry.today.cta.btn` | 2027 신년운세 2,990원 보기 | 2027年新年運勢 ¥680 を見る / See the 2027 New Year reading — $4.99 | index.html L5392 td-cta button |
| `entry.dream.cta.btn` | 2027 신년운세 2,990원 보기 | 2027年新年運勢 ¥680 を見る / See the 2027 New Year reading — $4.99 | index.html L5575 dr-ny button |
| `entry.pop.badge` | ✨ 2027 대표 풀이 | ✨ 2027年 代表鑑定 / ✨ 2027 flagship reading | index.html L7619 pj-poptile .pj-hero-badge |
| `entry.pop.alt` | 2027 신년 |  | index.html L7621 img alt |
| `entry.pop.kicker.year` | 신년 | 新年 / New Year | index.html L7621 .pj-ny-lbl i |
| `entry.pop.kicker.year2` | 2027 |  | index.html L7621 .pj-ny-lbl b |
| `entry.pop.title` | 2027 신년 결 · 2,990원 | 2027 新年の運勢・¥680 / 2027 New Year reading · $4.99 | index.html L7622 strong |
| `entry.pop.sub` | 커피 한 잔 값으로 보는 2027 나의 운세 · 열두 달 흐름 | コーヒー一杯分で見る2027年の運勢・十二か月の流れ / Your 2027 fortune for a cup of coffee · the flow of all twelve months | index.html L7622 em |
| `entry.pop.go` | 보러 가기 › | 見に行く › / View › | index.html L7623 .pj-go |
| `entry.overlay.title` | 2027 신년 결 |  | index.html L5864 openOv("newyear") ovT.textContent |
| `entry.overlay.eb` | 2027 신년 결 · 2,990원 | 2027 新年の運勢・¥680 / 2027 New Year reading · $4.99 | index.html L5790 renderNewYear .ov-eb |
| `entry.overlay.h2` | 2027년 정미(丁未)년,<br>그대의 한 해 결 |  | index.html L5791 renderNewYear .ov-h2 |
| `entry.overlay.sub` | 커피 한 잔 값으로 보는 2027 나의 운세 ❤️<br>생년월일을 넣으면 내 사주와 2027년 정미년의 관계를 먼저 보여 드려요.<br><br>한 해 총평과 열두 달 전체는 2,990원으로 펼쳐져요. |  | index.html L5792 renderNewYear .ov-sub |
| `free.overlay.label.birthday` | 태어난 날 |  | index.html L5795 .ov-lab |
| `free.overlay.cal.solar` | 양력 | 新暦 / Solar | index.html L5795 #nyCal |
| `free.overlay.cal.lunar` | 음력 | 旧暦 / Lunar | index.html L5795 #nyCal |
| `free.overlay.label.year` | 년 | 年 / Year | index.html L5796 label |
| `free.overlay.label.month` | 월 | 月 / Month | index.html L5796 label |
| `free.overlay.label.day` | 일 | 日 / Day | index.html L5796 label |
| `free.overlay.leap` | 윤달에 태어났어요 | 閏月生まれです / Born in a leap month | index.html L5797 #nyLeapRow |
| `free.overlay.time.label` | 태어난 시각 (선택) | 生まれた時刻（任意） / Time of birth (optional) | index.html L5798 .ov-tlab |
| `free.overlay.time.placeholder` | 예: 오후 2:30 |  | index.html L5798 #nyTi placeholder |
| `free.overlay.time.aria` | 태어난 시각 직접 입력 |  | index.html L5798 #nyTi aria-label |
| `free.overlay.go` | 2027년 한 해 결 보기 |  | index.html L5800 #nyGo |
| `free.overlay.privacy` | 적어 주신 정보는 사주를 읽는 데만 써요. 무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요. |  | index.html L5801 .ov-note |
| `scr.renderNewYear.223` | 음력 | 旧暦 / Lunar | index.html L5788 (fn=renderNewYear) |
| `scr.renderNewYear.224` | <p class="ov-eb">2027 신년 결 · 2,990원</p> |  | index.html L5790 (fn=renderNewYear) |
| `scr.renderNewYear.225` | <h2 class="ov-h2">2027년 정미(丁未)년,<br>그대의 한 해 결</h2> |  | index.html L5791 (fn=renderNewYear) |
| `scr.renderNewYear.226` | <p class="ov-sub">커피 한 잔 값으로 보는 2027 나의 운세 ❤️<br>생년월일을 넣으면 내 사주와 2027년 정미년의 관계를 먼저 보여 드려요.<br><br>한 해 총평과 열두 달 전체는 2,990원으로 펼쳐져요.</p> |  | index.html L5792 (fn=renderNewYear) |
| `scr.renderNewYear.227` | <div class="ov-calrow"><span class="ov-lab" style="margin:0">태어난 날</span><div class="ov-seg" id="nyCal"><button type="button" data-v="sol" aria-pressed=" |  | index.html L5794 (fn=renderNewYear) |
| `scr.renderNewYear.228` | ">양력</button><button type="button" data-v="lun" aria-pressed=" |  | index.html L5794 (fn=renderNewYear) |
| `scr.renderNewYear.229` | ">음력</button></div></div> |  | index.html L5794 (fn=renderNewYear) |
| `scr.renderNewYear.230` | <div class="ov-dg"><label>년<input class="ov-inp" id="nyY" type="text" inputmode="numeric" maxlength="4" autocomplete="off" placeholder="1995" value=" |  | index.html L5795 (fn=renderNewYear) |
| `scr.renderNewYear.231` | "></label><label>월<input class="ov-inp" id="nyM" type="text" inputmode="numeric" maxlength="2" autocomplete="off" placeholder="05" value=" |  | index.html L5795 (fn=renderNewYear) |
| `scr.renderNewYear.232` | "></label><label>일<input class="ov-inp" id="nyD" type="text" inputmode="numeric" maxlength="2" autocomplete="off" placeholder="15" value=" |  | index.html L5795 (fn=renderNewYear) |
| `scr.renderNewYear.233` | >윤달에 태어났어요</label> |  | index.html L5796 (fn=renderNewYear) |
| `scr.renderNewYear.234` | <div class="ov-gtime"><label class="ov-tlab" for="nyTi">태어난 시각 (선택)</label><input id="nyT" type="hidden" value=" |  | index.html L5797 (fn=renderNewYear) |
| `scr.renderNewYear.235` | "><input id="nyTi" class="tin ov-tin" type="text" inputmode="text" autocomplete="off" maxlength="14" placeholder="예: 오후 2:30" aria-label="태어난 시각 직접 입력"> |  | index.html L5797 (fn=renderNewYear) |
| `scr.renderNewYear.236` | <p class="ovhint ov-gthint">비워 두면 여섯 글자만 보여요. 시각까지 넣으면 여덟 글자로 더 세밀하게 봐요.</p><label class="ov-ck ov-gtck"><input type="checkbox" id="nyU"  |  | index.html L5797 (fn=renderNewYear) |
| `scr.renderNewYear.237` | >태어난 시각을 몰라요</label></div> |  | index.html L5797 (fn=renderNewYear) |
| `scr.renderNewYear.238` | <button type="button" class="main" id="nyGo">2027년 한 해 결 보기</button> |  | index.html L5799 (fn=renderNewYear) |
| `scr.renderNewYear.239` | <p class="ov-note">적어 주신 정보는 사주를 읽는 데만 써요. 무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요.</p> |  | index.html L5800 (fn=renderNewYear) |
| `scr.nyGo.240` | 년, 월, 일을 모두 적어 주세요. |  | index.html L5811 (fn=nyGo) |
| `scr.nyGo.241` | 태어난 시각을 '오후 2:30' 또는 '14:30'처럼 적어 주시거나 '태어난 시각을 몰라요'를 체크해 주세요. |  | index.html L5813 (fn=nyGo) |
| `scr.nyGo.242` | 오전인지 오후인지 함께 적어 주세요. (예: 오후 2:30) |  | index.html L5814 (fn=nyGo) |
| `scr.nyGo.243` | 없는 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.244` | 한 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.245` | 두 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.246` | 세 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.247` | 네 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.248` | 다섯 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.249` | 여섯 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.250` | 일곱 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.251` | 여덟 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.252` | 아홉 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.253` | 열 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.254` | 열한 |  | index.html L5823 (fn=nyGo) |
| `scr.nyGo.255` | 열두 |  | index.html L5823 (fn=nyGo) |

## 2. 무료 화면 + 유료 결과 공통 (십성 총평·다섯 갈래 한 줄 등) — 135개

| ID | 한국어 | i18n_v3 (JA / EN) | 위치 |
|---|---|---|---|
| `NY.비견.t` | 내 발로 서는 해 |  | index.html L5593 var NY |
| `NY.비견.b` | 나와 같은 기운이 한 해 내내 곁을 지켜, 스스로 정하고 밀고 나가는 힘이 커지는 흐름이에요. 미뤄 둔 독립이나 새 출발을 준비하기 좋고, 뜻이 맞는 사람을 만나기도 쉬워요. 다만 고집이 세지기 쉬우니 중요한 결정은 한 번 더 의견을 들어 보세요. |  | index.html L5593 var NY |
| `NY.겁재.t` | 경쟁 속에서 단단해지는 해 |  | index.html L5593 var NY |
| `NY.겁재.b` | 비슷한 사람과 자리를 두고 견주는 일이 늘어나는 흐름이에요. 부딪히는 만큼 내 기준이 또렷해지고, 함께 움직이면 혼자보다 멀리 가요. 충동적인 지출이나 보증처럼 남의 일에 휘말리는 결정은 천천히 하세요. |  | index.html L5593 var NY |
| `NY.식신.t` | 재주가 꽃피는 해 |  | index.html L5593 var NY |
| `NY.식신.b` | 내 안의 재주와 여유가 자연스럽게 흘러나오는 흐름이에요. 배우고 만들고 나누는 일에 기운이 실리고, 몸과 마음도 한결 편안해지기 쉬워요. 좋아하는 일을 작게라도 꾸준히 이어 가면 한 해 끝에 결과가 남기 쉬워요. |  | index.html L5593 var NY |
| `NY.상관.t` | 틀을 넘어 표현하는 해 |  | index.html L5593 var NY |
| `NY.상관.b` | 새로운 생각과 하고 싶은 말이 많아지는 흐름이에요. 익숙한 방식을 바꾸거나 내 이름을 걸고 무언가를 보여 주기 좋은 때예요. 다만 말이 날카로워지기 쉬우니 윗사람·계약 앞에서는 한 번 다듬어서 전하세요. |  | index.html L5593 var NY |
| `NY.편재.t` | 발이 넓어지는 해 |  | index.html L5593 var NY |
| `NY.편재.b` | 바깥에서 사람과 기회가 활발히 들어오는 흐름이에요. 새 일, 새 만남, 새 장소에서 뜻밖의 연결이 생기기 쉬워요. 들어오는 만큼 나가기도 쉬우니, 벌이기 전에 꼭 남길 것 하나를 먼저 정해 두세요. |  | index.html L5593 var NY |
| `NY.정재.t` | 차곡차곡 쌓이는 해 |  | index.html L5593 var NY |
| `NY.정재.b` | 꼼꼼히 챙긴 만큼 손에 남는 흐름이에요. 생활과 일의 질서를 세우고, 약속을 지켜 신뢰를 쌓기 좋은 때예요. 큰 한 방보다 작은 습관이 한 해를 바꿔 놓아요. |  | index.html L5593 var NY |
| `NY.편관.t` | 버티며 커지는 해 |  | index.html L5593 var NY |
| `NY.편관.b` | 책임과 압박이 함께 들어오는 흐름이에요. 버거운 일이 생기기 쉽지만, 하나씩 넘길 때마다 실력과 자리가 단단해져요. 몸이 보내는 신호를 무시하지 말고, 쉬는 날을 달력에 먼저 적어 두세요. |  | index.html L5593 var NY |
| `NY.정관.t` | 자리가 반듯해지는 해 |  | index.html L5593 var NY |
| `NY.정관.b` | 질서와 책임감이 살아나 인정받기 쉬운 흐름이에요. 시험·평가·승진처럼 결과가 드러나는 일에 힘이 붙고, 반듯한 태도가 눈에 띄어요. 새 일을 벌이기보다 맡은 일을 깔끔히 마무리할 때 결이 빛나요. |  | index.html L5593 var NY |
| `NY.편인.t` | 깊어지는 해 |  | index.html L5593 var NY |
| `NY.편인.b` | 혼자만의 시간에 기운이 모이는 흐름이에요. 공부·연구·자격 준비처럼 깊이 파고드는 일이 잘 맞고, 직감도 잘 서요. 생각이 많아져 마음이 무거워질 수 있으니 가벼운 산책과 대화를 곁에 두세요. |  | index.html L5593 var NY |
| `NY.정인.t` | 도움이 닿는 해 |  | index.html L5593 var NY |
| `NY.정인.b` | 주변의 따뜻한 손길과 배움이 들어오는 흐름이에요. 윗사람·가족·스승의 조언이 길이 되기 쉽고, 문서와 계약도 힘을 얻어요. 혼자 끙끙대기보다 먼저 묻고 기대는 쪽이 한 해를 가볍게 해요. |  | index.html L5593 var NY |
| `NYS.비견.0` | 나와 같은 기운 |  | index.html L5660 var NYS |
| `NYS.겁재.0` | 나와 닮았지만 겨루는 기운 |  | index.html L5660 var NYS |
| `NYS.식신.0` | 내가 만들어 내는 기운 |  | index.html L5660 var NYS |
| `NYS.상관.0` | 틀을 깨고 드러내는 기운 |  | index.html L5660 var NYS |
| `NYS.편재.0` | 넓게 오가는 재물의 기운 |  | index.html L5660 var NYS |
| `NYS.정재.0` | 차곡차곡 쌓는 재물의 기운 |  | index.html L5660 var NYS |
| `NYS.편관.0` | 나를 밀어붙이는 기운 |  | index.html L5660 var NYS |
| `NYS.정관.0` | 나를 바로 세우는 기운 |  | index.html L5660 var NYS |
| `NYS.편인.0` | 깊이 파고드는 기운 |  | index.html L5660 var NYS |
| `NYS.정인.0` | 나를 도와주는 기운 |  | index.html L5660 var NYS |
| `NY1990.A.비견.0.0` | 내 몫을 분명히 할수록 남아요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.비견.1.0` | 내 이름을 건 일이 힘을 받아요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.비견.2.0` | 비슷한 처지의 친구가 큰 힘이에요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.비견.3.0` | 서로의 시간을 지켜 주면 편해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.비견.4.0` | 혼자 다 하려다 지치기 쉬워요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.겁재.0.0` | 나갈 돈부터 막는 해예요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.겁재.1.0` | 견주는 만큼 실력이 늘어요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.겁재.2.0` | 가까울수록 선이 있어야 오래가요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.겁재.3.0` | 둘의 일은 둘이서만 정해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.겁재.4.0` | 조급함을 내려놓는 연습이 필요해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.식신.0.0` | 솜씨가 돈으로 이어져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.식신.1.0` | 꾸준히 만든 것이 결과로 남아요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.식신.2.0` | 함께 먹고 웃는 자리가 늘어요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.식신.3.0` | 다정한 말이 자연스럽게 나와요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.식신.4.0` | 편안함이 느슨함이 되지 않게 해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.상관.0.0` | 내 생각이 돈 버는 길을 열어요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.상관.1.0` | 틀을 바꾸는 말이 통하는 해예요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.상관.2.0` | 솔직함이 매력도 되고 상처도 줘요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.상관.3.0` | 표현이 많아 사이가 뜨거워져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.상관.4.0` | 머리가 바빠 잠이 얕아지기 쉬워요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편재.0.0` | 들어오고 나가는 돈이 함께 커져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편재.1.0` | 밖으로 나갈수록 일이 생겨요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편재.2.0` | 발이 넓어지는 해예요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편재.3.0` | 새로운 곳에서 마음이 열려요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편재.4.0` | 바쁜 날이 이어지기 쉬워요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정재.0.0` | 차곡차곡 쌓이는 해예요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정재.1.0` | 맡은 일이 믿음으로 돌아와요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정재.2.0` | 오래 볼 사람이 가려져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정재.3.0` | 살림 이야기가 잘 풀려요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정재.4.0` | 걱정이 몸을 굳게 하기 쉬워요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편관.0.0` | 급히 나갈 돈에 미리 대비해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편관.1.0` | 무거운 일을 맡으며 단단해져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편관.2.0` | 부탁을 다 들어주면 지쳐요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편관.3.0` | 바쁜 날일수록 짧은 안부가 힘이에요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편관.4.0` | 쉬는 것도 할 일에 넣어요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정관.0.0` | 정해 둔 규칙이 돈을 지켜요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정관.1.0` | 자리와 약속이 또렷해져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정관.2.0` | 예의를 지킬수록 편해져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정관.3.0` | 앞날 이야기를 하기 좋아요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정관.4.0` | 남의 눈을 내려놓는 때가 필요해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편인.0.0` | 알아보는 데 쓰는 돈을 살펴요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편인.1.0` | 깊이 파는 공부가 빛나요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편인.2.0` | 적은 사람과 깊게 만나요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편인.3.0` | 생각을 말로 꺼내야 통해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.편인.4.0` | 생각을 멈추는 때가 필요해요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정인.0.0` | 받을 수 있는 도움을 챙겨요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정인.1.0` | 배운 것이 자리로 이어져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정인.2.0` | 도와주는 어른이 나타나기 쉬워요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정인.3.0` | 돌봄을 주고받으며 가까워져요 |  | index.html L2799 var NY1990.A |
| `NY1990.A.정인.4.0` | 기대는 마음이 미루기가 되지 않게 해요 |  | index.html L2799 var NY1990.A |
| `scr.newYear.011` | 2027년 한 해 총평 |  | index.html L5607 (fn=newYear) |
| `scr.newYear.012` | 2027년에 조심할 것:  |  | index.html L5608 (fn=newYear) |
| `scr.newYear.013` | <b>힘이 붙는 달</b><br> |  | index.html L5609 (fn=newYear) |
| `scr.newYear.014` | 열두 달 이야기는 아직 남아 있어요. |  | index.html L5610 (fn=newYear) |
| `scr.newYear.015` | 새해 흐름을 가볍게 읽은 이야기예요. 건강·법·돈에 관한 결정은 꼭 전문가와 상의해 주세요. |  | index.html L5611 (fn=newYear) |
| `scr.bonus.050` | 비견 |  | index.html L5661 (fn=bonus) |
| `scr.bonus.051` | 겁재 |  | index.html L5661 (fn=bonus) |
| `scr.bonus.052` | 식신 |  | index.html L5662 (fn=bonus) |
| `scr.bonus.053` | 상관 |  | index.html L5662 (fn=bonus) |
| `scr.bonus.054` | 편재 |  | index.html L5663 (fn=bonus) |
| `scr.bonus.055` | 정재 |  | index.html L5663 (fn=bonus) |
| `scr.bonus.056` | 편관 |  | index.html L5664 (fn=bonus) |
| `scr.bonus.057` | 정관 |  | index.html L5664 (fn=bonus) |
| `scr.bonus.058` | 편인 |  | index.html L5665 (fn=bonus) |
| `scr.bonus.059` | 정인 |  | index.html L5665 (fn=bonus) |
| `scr.box.148` | <p class="ny-twohd"><span>2027년, 이 두 가지만 기억하세요</span></p> |  | index.html L5727 (fn=box) |
| `scr.box.149` | 확실하게 밀고 나갈 것 |  | index.html L5727 (fn=box) |
| `scr.box.150` | 주의할 달과 피할 것 |  | index.html L5727 (fn=box) |
| `scr.box.151` | 이어지는 이야기</span><h3>이유 세 가지와 좋은 날 3일</h3></section> |  | index.html L5729 (fn=box) |
| `scr.box.152` | 이어지는 이야기</span><h3>피할 것과 비켜 갈 날</h3></section> |  | index.html L5730 (fn=box) |
| `scr.box.153` | <div class="ny-act"><p class="ny-wh">이달의 좋은 날 3일</p><div class="ny-dl"> |  | index.html L5732 (fn=box) |
| `scr.box.154` | 일</small></span><div><em> |  | index.html L5732 (fn=box) |
| `scr.box.155` | <div class="ny-act"><p class="ny-wh">이것만은 피하세요</p><p class="ny-no"> |  | index.html L5733 (fn=box) |
| `scr.box.156` | <small>이달에 드는  |  | index.html L5733 (fn=box) |
| `scr.box.157` | 의 힘이 지나칠 때 나오는 버릇이에요</small></p><p class="ny-wh ny-in">큰일은 이날을 비켜 가세요</p><div class="ny-dl"> |  | index.html L5733 (fn=box) |
| `scr.box.158` | 일</small></span><div><b> |  | index.html L5733 (fn=box) |
| `scr.nyFirstSentence.221` | 힘이 실리는 자리와 잠시 쉬어 가는 자리가 함께 보여요. |  | index.html L5773 (fn=nyFirstSentence) |
| `scr.nyFirstSentence.222` | 2027년에 조심할 것: 서두른 결정과 무리한 일정은 하루 묵혀 두는 편이 좋아요. |  | index.html L5774 (fn=nyFirstSentence) |
| `scr.nyFreeLines.256` | <section class="nf"><h3>2027년, 나에게 한 줄씩</h3><ul> |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.257` | 일 | 日 / Day | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.258` | 사랑 |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.259` | 마음 |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.260` | </ul><p>열두 달 가운데 <b>힘이 붙는 달이  |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.261` |  달</b> |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.262` | , <b>쉬어 갈 달이  |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.263` | , <b>하던 대로 이어 갈 달이  |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyFreeLines.264` |  있어요.</p></section> |  | index.html L5826 (fn=nyFreeLines) |
| `scr.nyShowResult.265` | 2027년 정미(丁未)년 |  | index.html L5833 (fn=nyShowResult) |
| `scr.nyShowResult.266` | <div class="ny-best"><span class="ny-bestlb">비교적 밝게 잡히는 달</span><div class="ny-bm"><b> |  | index.html L5834 (fn=nyShowResult) |
| `scr.nyShowResult.267` | 월 ·  |  | index.html L5834 (fn=nyShowResult) |
| `scr.nyShowResult.268` | </span></div><p class="ny-why"><b>근거</b>  |  | index.html L5834 (fn=nyShowResult) |
| `scr.nyShowResult.269` | <p class="ny-why">힘이 가장 실리는 달이라, 아래 「확실하게 밀고 나갈 것」도 이달에 맞췄어요.</p></div> |  | index.html L5834 (fn=nyShowResult) |
| `scr.nyShowResult.270` | <div class="ny-best"><span class="ny-bestlb">비교적 밝게 잡히는 달</span><div class="ny-bm"><b class="ny-blurmo" aria-hidden="true">2027년 ●월</b></div><p class="ny-why">내 사주에 가장 힘이 실리는 달과 이유</p></div> |  | index.html L5834 (fn=nyShowResult) |
| `scr.nyShowResult.271` | <div class="ny-all"><p class="ny-allhd">2027년 열두 달 전체</p><p class="ny-yr">사주의 새해는 1월 1일이 아니라 <b>입춘(2월 4일)</b>에 시작해요. 그래서 <b>2027년 2월부터 2028년 1월까지</b>가 정미년 열두 달이에요.</p> |  | index.html L5838 (fn=nyShowResult) |
| `scr.nyShowResult.272` | 월</span></div> |  | index.html L5841 (fn=nyShowResult) |
| `scr.nyShowResult.273` | <p class="ny-yr">사주의 새해는 1월 1일이 아니라 <b>입춘(2월 4일)</b>에 시작해요. 그래서 <b>2027년 2월부터 2028년 1월까지</b>가 정미년 열두 달이에요.</p><div class="ny-lock"><div class="ny-locklist" aria-hidden="true"> |  | index.html L5843 (fn=nyShowResult) |
| `scr.nyShowResult.274` | </b><p>열두 달마다 흐름과 근거, 해 볼 것까지 모두 담겨 있어요.</p> |  | index.html L5844 (fn=nyShowResult) |
| `scr.nyShowResult.275` | <button type="button" class="main" id="nyBuy" data-url="https://www.latpeed.com/products/edFxr">2,990원으로 열두 달 펼쳐 보기</button> |  | index.html L5845 (fn=nyShowResult) |
| `scr.nyShowResult.276` | <p class="ny-pn" id="nyPn">결제하기를 누르면 8자리 '풀이 번호'가 자동으로 복사돼요. 래피드 결제 화면의 '풀이 번호' 한 칸에 붙여넣기만 하면 돼요.</p></div></div> |  | index.html L5846 (fn=nyShowResult) |
| `scr.nyShowResult.277` | <div class="ny-hd"><span class="ny-chip">2027 신년 결</span><span class="ny-sub">정미(丁未)년 · 내 일간  |  | index.html L5851 (fn=nyShowResult) |
| `scr.nyShowResult.278` | ) 기준</span></div> |  | index.html L5851 (fn=nyShowResult) |
| `scr.nyShowResult.279` | <h2 class="ny-title">2027년 <span class="nw">정미(丁未)년,</span> 그대의 한 해 결</h2> |  | index.html L5852 (fn=nyShowResult) |
| `scr.nyShowResult.280` | <p class="ny-for">내 일간 <b> |  | index.html L5853 (fn=nyShowResult) |
| `scr.nyShowResult.281` | )</b> × 2027년 천간 <b>丁(정화)</b> = <b> |  | index.html L5853 (fn=nyShowResult) |
| `scr.nyShowResult.282` | </span>나머지는 이어지는 이야기에 있어요</p> |  | index.html L5854 (fn=nyShowResult) |

## 3. 유료 PDF 책(newyear_report.html) 고정 글 — 3쪽 · 이미지 0장 — 14개

| ID | 한국어 | i18n_v3 (JA / EN) | 위치 |
|---|---|---|---|
| `paid_pdf.doc_title` | 팔자결 · 2027 신년 결 |  | templates/newyear_report.html <title> |
| `paid_pdf.eyebrow` | 팔자결 · 2027 신년 결 |  | templates/newyear_report.html .eyebrow |
| `paid_pdf.h1.name` | {name}님의<br>2027년 정미(丁未)년, 한 해 결 |  | templates/newyear_report.html h1.title (이름 있을 때) |
| `paid_pdf.h1.noname` | {{ d.title }} |  | templates/newyear_report.html h1.title (이름 없을 때 → 무료 결과 제목 그대로) |
| `paid_pdf.howto.h2` | 이 PDF 보는 법 |  | templates/newyear_report.html .card h2 |
| `paid_pdf.howto.p` | 한 해의 큰 결은 위 총평에, 달마다의 흐름은 다음 장 열두 달에 담았어요. 비교적 밝게 잡히는 달을 중심에 두고, 나머지 달은 힘의 세기에 따라 “힘이 붙는 달 · 이어 가기 좋은 달 · 잠시 지키는 달 · 쉬어 가는 달”로 나눠 적었어요. 점수나 확률이 아니라 흐름의 근거를 함께 읽어 주세요. |  | templates/newyear_report.html .card p |
| `paid_pdf.orderno` | 주문번호 {payment_id} |  | templates/newyear_report.html .brand span |
| `paid_pdf.brand` | 팔자결 |  | templates/newyear_report.html .brand b |
| `paid_pdf.p2.eyebrow_small` | 열두 달 전체 |  | templates/newyear_report.html page2 .eyebrow small |
| `paid_pdf.p2.h2` | 2027년 열두 달 — 나머지 열한 달 |  | templates/newyear_report.html page2 h2 |
| `paid_pdf.p2.sub` | 비교적 밝게 잡히는 달을 뺀 나머지 달마다의 흐름과 근거예요. 달의 경계는 절입(입춘 무렵 시작) 기준이에요. |  | templates/newyear_report.html page2 .sub |
| `paid_pdf.p2.foot` | 방향을 살피는 참고용 이야기이며, 풀이 글은 AI로 작성했어요. · 팔자결 |  | templates/newyear_report.html page2 .foot |
| `paid_pdf.p3.h2` | 2027년 열두 달 — 이어서 |  | templates/newyear_report.html page3 h2 |
| `paid_pdf.p3.foot` | 방향을 살피는 참고용 이야기이며, 풀이 글은 AI로 작성했어요. 건강·법·돈에 관한 결정은 꼭 전문가와 상의해 주세요. · 팔자결 |  | templates/newyear_report.html page3 .foot |

## 4. 유료 화면 감싸개(newyear_screen.html) 고정 글 — 4개

| ID | 한국어 | i18n_v3 (JA / EN) | 위치 |
|---|---|---|---|
| `paid_screen.doc_title` | 2027 신년 결 · 팔자결 |  | templates/newyear_screen.html <title> |
| `paid_screen.h` | 2027 신년 결 |  | templates/newyear_screen.html .scr-h b |
| `paid_screen.foot1` | 사주를 바탕으로 한 참고용 풀이예요. 풀이 글은 AI로 만들었어요. |  | templates/newyear_screen.html .scr-f |
| `paid_screen.foot2` | 이 화면은 받은 링크로 {retention_days}일 동안 다시 볼 수 있어요. |  | templates/newyear_screen.html .scr-f |

## 5. 공용 UI — 신년 오버레이가 함께 쓰는 문구 — 32개

| ID | 한국어 | i18n_v3 (JA / EN) | 위치 |
|---|---|---|---|
| `shared.clock.aria.group` | 태어난 시각 고르기 |  | clkHTML() aria-label |
| `shared.clock.aria.ap` | 오전 오후 |  | clkHTML() aria-label |
| `shared.clock.am` | 오전 | 午前 / AM | clkHTML() button[data-ap=am] |
| `shared.clock.pm` | 오후 | 午後 / PM | clkHTML() button[data-ap=pm] |
| `shared.clock.output` | 눌러서 시각을 골라 주세요 |  | clkHTML() output |
| `shared.clock.aria.hour` | 시 고르기 |  | clkHTML() aria-label |
| `shared.clock.aria.minute` | 분 고르기 |  | clkHTML() aria-label |
| `shared.clock.cap.hour` | 시 | 時 / hr | clkHTML() .clk-cap |
| `shared.clock.cap.minute` | 분 | 分 / min | clkHTML() .clk-cap |
| `shared.clock.step.minus` | 1분 빼기 | 1分戻す / −1 min | clkHTML() .clk-stp |
| `shared.clock.step.plus` | 1분 더하기 | 1分進める / +1 min | clkHTML() .clk-stp |
| `shared.clock.aria.hbtn` | {h}시 |  | clkHTML() aria-label |
| `shared.clock.aria.mbtn` | {mm}분 |  | clkHTML() aria-label |
| `shared.birth.err.ymd` | 년, 월, 일을 모두 적어 주세요. |  | k() (withBirth) |
| `shared.birth.err.year` | 태어난 해를 다시 확인해 주세요. |  | k() (withBirth) |
| `shared.birth.err.month` | 월은 1~12 사이로 적어 주세요. |  | k() (withBirth) |
| `shared.birth.err.lunar_until` | 음력은 2025년까지 바꿔 드려요. 그 뒤 날짜는 양력으로 넣어 주세요. |  | k() (withBirth) |
| `shared.birth.err.no_leap` | 그해 음력 {t}월에는 윤달이 없어요. |  | k() (withBirth) |
| `shared.birth.err.lunar_days` | 음력 {e}년 {t}월은 {mx}일까지 있어요. |  | k() (withBirth) |
| `shared.birth.err.future` | 오늘 이후 날짜는 넣을 수 없어요. |  | k() (withBirth) |
| `shared.birth.err.feb28` | {e}년 2월은 28일까지 있어요. |  | k() (withBirth) |
| `shared.birth.err.month_days` | {t}월은 {mx}일까지 있어요. |  | k() (withBirth) |
| `shared.birth.err.time_required` | 태어난 시각을 넣어 주시거나 '태어난 시각을 몰라요'를 체크해 주세요. |  | k() (withBirth) |
| `shared.birth.err.date_again` | 날짜를 다시 확인해 주세요. |  | withBirth() catch |
| `shared.birth.err.birth_again` | 생년월일을 다시 확인해 주세요. |  | chartOf() fallback |
| `shared.birth.guard.future` | 오늘 이후 날짜는 넣을 수 없어요 |  | bdGuard() FUT |
| `shared.birth.guard.day_lunar` | 음력 {mn}월은 {md}일까지 있어요 |  | bdGuard() dayMsg() |
| `shared.birth.guard.day` | {mn}월은 {md}일까지 있어요 |  | bdGuard() dayMsg() |
| `shared.birth.guard.day_range` | 일은 1~{md}까지예요 |  | bdGuard() dayMsg() |
| `shared.birth.guard.year_old` | 태어난 해를 다시 확인해 주세요 |  | bdGuard() input |
| `shared.birth.guard.month_range` | 월은 1~12까지예요. 일은 옆 칸에 적어 주세요 |  | bdGuard() input |
| `shared.paynote` | 결제하기를 누르면 8자리 '풀이 번호'가 자동으로 복사돼요. 래피드 결제 화면의 '풀이 번호' 한 칸에 붙여넣기만 하면 돼요. |  | PAYNOTE (index.html L3385) — #nyBuy 클릭 시 #nyPn에 표시 |

