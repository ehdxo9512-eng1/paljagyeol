/* ==========================================================================
   팔자결 · 몽실(구름 도사 꼬마) 카카오 로그인 + 내 풀이 보관함 + 하단 탭바
   2026-12-26 사본 모듈 (index_v15_kakao_staging.html 전용 · 라이브 미반영)
   - 로그인은 선택: 로그인하지 않아도 기존 무료 풀이·결제 흐름 그대로.
   - 새 조각: #pjTabbar(홈·인기·보관함·마이) · #loginSheet(몽실) · #pjLibView ·
              #pjMyView(출생 정보 저장·자동 입력) · #pjPopularView · #privacySheet
   ========================================================================== */
(function () {
  'use strict';
  if (window.__pjMongsil) return;
  window.__pjMongsil = true;

  var PROD_HOST = /(^|\.)paljagyeol\.com$/i.test(location.hostname);
  var API = (typeof window.PJ_API_BASE === 'string')
    ? window.PJ_API_BASE.replace(/\/+$/, '')
    : (PROD_HOST ? 'https://api.paljagyeol.com' : location.origin);

  var TAB_KEYS = ['home', 'popular', 'library', 'my'];
  var SHEET_COOLDOWN_MS = 7 * 24 * 3600 * 1000;
  var TOPIC_IC = { newyear: '신년', love: '연애', work: '일', wealth: '재물', relation: '인연', baby: '아기', free: '무료' };
  var TOPIC_CLS = { newyear: 't1', work: 't2', wealth: 't3', love: 't4', relation: 't5', baby: 't6', free: 't7' };
  var TOPIC_LABEL = { newyear: '2027 신년 결', love: '연애·결혼', work: '일·이직', wealth: '재물·돈길', relation: '인연·귀인', baby: '임신·아기', free: '무료 풀이' };
  var FALLBACK_CITIES = ['서울', '부산', '인천', '대구', '대전', '광주', '수원', '울산', '세종', '제주', '춘천', '청주', '전주', '창원', '포항'];

  var state = {
    me: null,
    loginEnabled: true,   // /api/auth/me enabled (KAKAO_LOGIN_ENABLED) — false면 로그인 UI를 숨긴다
    birth: null,      // /api/auth/profile/birth profile (없으면 null)
    tab: 'home',
    items: null,      // 로그인 상태 보관함 항목
    filter: 'all',
    claimBusy: false,
    savedMain: null,
    paySheetShown: false,
    lastFocus: null
  };

  /* ------------------------------ 유틸 ------------------------------ */
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function disp(e, type) { try { e.dispatchEvent(new Event(type, { bubbles: true })); } catch (err) { } }
  function svgUse(id, cls) {
    var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    s.setAttribute('aria-hidden', 'true');
    if (cls) s.setAttribute('class', cls);
    var u = document.createElementNS('http://www.w3.org/2000/svg', 'use');
    u.setAttribute('href', '#' + id);
    s.appendChild(u);
    return s;
  }
  function pad2(n) { return ('0' + n).slice(-2); }
  function won(n) { try { return Number(n || 0).toLocaleString('ko-KR') + '원'; } catch (e) { return (n || 0) + '원'; } }
  function fmtDate(iso) {
    try {
      var d = new Date(iso);
      if (isNaN(d.getTime())) return '';
      return (d.getMonth() + 1) + '월 ' + d.getDate() + '일';
    } catch (e) { return ''; }
  }
  function koTime(hhmm) {
    var m = String(hhmm || '').match(/^(\d{1,2}):(\d{2})$/);
    if (!m) return String(hhmm || '');
    var h = +m[1], mi = m[2];
    if (h < 12) return '오전 ' + (h === 0 ? 12 : h) + ':' + mi;
    return '오후 ' + (h === 12 ? 12 : h - 12) + ':' + mi;
  }
  function to24(text) {
    var t = String(text || '').trim();
    if (!t) return '';
    var ap = '';
    var mm = t.match(/^(오전|오후|am|pm)\s*/i);
    if (mm) { ap = mm[1].toLowerCase(); t = t.slice(mm[0].length); }
    t = t.replace(/[시時]/g, ':').replace(/분/g, '');
    var nums = t.match(/\d{1,2}/g);
    if (!nums) return '';
    var h = +nums[0], mi = nums[1] ? +nums[1] : 0;
    if ((ap === '오후' || ap === 'pm') && h < 12) h += 12;
    if ((ap === '오전' || ap === 'am') && h === 12) h = 0;
    if (h < 0 || h > 23 || mi < 0 || mi > 59) return '';
    return pad2(h) + ':' + pad2(mi);
  }
  function toDateYMD(s) {
    var d = String(s || '').replace(/[^0-9]/g, '');
    if (d.length === 8) return d.slice(0, 4) + '-' + d.slice(4, 6) + '-' + d.slice(6, 8);
    var m = String(s || '').match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
    if (m) return m[1] + '-' + pad2(+m[2]) + '-' + pad2(+m[3]);
    return '';
  }

  /* ------------------------------ API ------------------------------ */
  function fetchJSON(path, opts) {
    opts = opts || {};
    var o = { method: opts.method || 'GET', credentials: 'include', cache: 'no-store', headers: { 'Accept': 'application/json' } };
    if (opts.body !== undefined) {
      o.headers['Content-Type'] = 'application/json';
      o.body = JSON.stringify(opts.body);
    }
    return fetch(API + path, o).then(function (r) {
      return r.text().then(function (t) {
        var j = null;
        try { j = t ? JSON.parse(t) : null; } catch (e) { j = null; }
        return { ok: r.ok, status: r.status, body: j };
      });
    });
  }
  function errMsg(res, fallback) {
    if (res && res.body && res.body.error && res.body.error.message) return res.body.error.message;
    return fallback || '문제가 생겼어요. 잠시 뒤 다시 시도해 주세요.';
  }

  /* ------------------------------ 토스트 ------------------------------ */
  var toastTimer = 0;
  function toast(msg, ms) {
    var t = $('pjToast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove('on'); }, ms || 2800);
  }

  /* ------------------------------ 로그인 상태 ------------------------------ */
  function refreshMe() {
    return fetchJSON('/api/auth/me').then(function (res) {
      var b = (res.ok && res.body && typeof res.body === 'object') ? res.body : null;
      // 서버 enabled:false(KAKAO_LOGIN_ENABLED=0)면 로그인 UI를 모두 숨긴다. 값이 없으면(구버전) 기존처럼 보인다.
      state.loginEnabled = !(b && b.enabled === false);
      state.me = (b && b.loggedIn) ? b.user : null;
      applyLoginMode();
      return state.me;
    }).catch(function () { state.me = null; return null; });
  }
  /* -------- 로그인 켜짐/꺼짐(KAKAO_LOGIN_ENABLED) — 꺼지면 카카오 버튼·로그인 전 배지·번호 연결 칸·로그인 문구를 숨긴다 -------- */
  function loginOff() { return state.loginEnabled === false; }
  function resultFootKeepText() {
    return loginOff()
      ? '이 기기에서 본 풀이는 보관함에서 다시 볼 수 있어요.'
      : state.me ? (hasCode() ? '결제한 풀이를 내 보관함에 이어 둘 수 있어요.' : '태어난 날을 저장해 두면 다음엔 다시 적지 않아도 돼요.')
      : '태어난 날을 저장해 두면 다음엔 안 적어도 돼요.\n결제한 풀이는 다른 기기에서도 30일 동안 열려요.';
  }
  function hasCode() { try { return /^[A-Z0-9]{8}$/i.test(String(localStorage.getItem('pj_last_draft') || '')); } catch (e) { return false; } }
  function footLabel() { return hasCode() ? '보관함에 담기' : state.me ? '태어난 날 저장하기' : '카카오로 시작하기'; }
  function footPlace() {   // 결제 칸 바로 아래(사업자 정보보다 위)로 옮긴다
    var f = $('pjResultFoot'), na = document.querySelector('#lock .nextact');
    if (f && na && na.previousElementSibling !== f) na.parentNode.insertBefore(f, na);
  }
  function footSync() {
    var rk = $('pjResultKeep'), b = $('pjSaveBtn'), f = $('pjResultFoot'), k = resultFootKeepText(), l = footLabel();
    if (rk && rk.textContent !== k) rk.textContent = k;
    if (b && b.firstChild && b.firstChild.textContent !== l) b.firstChild.textContent = l;
    if (f) { var h = (!hasCode() && (loginOff() || !!(state.me && state.birth))); if (f.hidden !== h) f.hidden = h; }
  }
  function applyLoginMode() {
    var off = loginOff();
    document.body.classList.toggle('pj-login-off', off);
    ['pjPopWho', 'pjLibWho', 'pjMyWho'].forEach(function (id) { var w = $(id); if (w) w.hidden = off; });
    var keep = $('pjKeepNote'); if (keep) keep.hidden = off;
    var localNote = $('pjLocalNote'); if (localNote) localNote.hidden = !off;
    var guest = $('pjMyGuest'); if (guest) guest.hidden = off || !!state.me;
    var localCard = $('pjMyLocal'); if (localCard) localCard.hidden = !off;
    var priv = $('pjPrivacyCard'); if (priv) priv.hidden = off;
    var footNote = $('pjFootNote'); if (footNote) footNote.hidden = off;
    var claimForm = $('pjClaimForm'); if (claimForm) claimForm.hidden = off;
    var bar = $('pjLibLoginBar'); if (bar) bar.hidden = off || !!state.me;
    footSync();
    var mySub = $('pjMySub'); if (mySub) mySub.textContent = off ? '이용 안내를 확인해요' : '내 계정과 이용 안내를 확인해요';
    if (off) {
      if ($('loginSheet') && !$('loginSheet').hidden) closeSheet(false);
      if ($('privacySheet') && !$('privacySheet').hidden) closePrivacySheet();
    }
  }
  function refreshBirth() {
    if (!state.me) { state.birth = null; return Promise.resolve(null); }
    return fetchJSON('/api/auth/profile/birth').then(function (res) {
      if (res.ok && res.body && res.body.profile) state.birth = res.body.profile;
      else state.birth = null;
      return state.birth;
    }).catch(function () { state.birth = null; return null; });
  }
  function loadLibrary() {
    return fetchJSON('/api/library').then(function (res) {
      if (res.status === 401) { state.items = []; return; }
      if (res.ok && res.body) state.items = res.body.items || [];
    }).catch(function () { if (!state.items) state.items = []; });
  }

  /* ------------------------------ 비회원 기기 목록(localStorage) ------------------------------ */
  function readGuest() {
    try {
      var a = JSON.parse(localStorage.getItem('pj_guest_library') || '[]');
      return Array.isArray(a) ? a.filter(function (x) { return x && typeof x === 'object'; }).slice(0, 20) : [];
    } catch (e) { return []; }
  }
  function writeGuest(arr) {
    try { localStorage.setItem('pj_guest_library', JSON.stringify((arr || []).slice(0, 20))); } catch (e) { }
  }
  /* 이 창에서 방금 본 무료 풀이(창을 닫으면 지워짐) — 서버로 보내지 않는다 */
  function backItems() {
    var ks = [];
    try { ks = (window.__pjBackList && window.__pjBackList()) || []; } catch (e) { }
    return ks.map(function (x) {
      return { id: null, kind: 'free', title: x.label + ' 무료 풀이', topic: x.key === 'ny' ? 'newyear' : x.key, topicLabel: x.label, productId: null, amount: 0,
        deliverable: 'free', pagesLabel: null, savedAt: null, lastOpenedAt: null, openable: true, reason: null, claimMethod: 'guest', openPath: null, pdfPath: null, _back: x.key };
    });
  }
  function guestAsItems() {
    return readGuest().map(function (x) {
      return {
        id: null, kind: x.kind || 'order', title: x.title || '내 풀이', topic: x.topic || null,
        topicLabel: TOPIC_LABEL[x.topic] || '풀이', productId: x.productId || null,
        amount: x.amount || 0, deliverable: x.deliverable || (x.kind === 'free' ? 'free' : 'pdf'),
        pagesLabel: x.pagesLabel || null, savedAt: x.at || x.savedAt || null, lastOpenedAt: null,
        openable: true, reason: null, claimMethod: 'guest', openPath: null, pdfPath: null,
        _code: (x.code || '').toUpperCase()
      };
    });
  }
  function ensureGuestDraftCode() {
    var code = '';
    try { code = String(localStorage.getItem('pj_last_draft') || '').toUpperCase(); } catch (e) { }
    if (!/^[A-Z0-9]{8}$/.test(code)) return null;
    var g = readGuest();
    if (g.some(function (x) { return (x.code || '').toUpperCase() === code; })) return code;
    g.unshift({ code: code, kind: 'order', title: '이 기기에서 본 최근 풀이', topic: null, productId: null, amount: null, deliverable: 'pdf', at: new Date().toISOString() });
    writeGuest(g);
    return code;
  }

  /* ------------------------------ 하단 탭바 · 화면 전환 ------------------------------ */
  function tabFromUrl() {
    try {
      var t = (new URLSearchParams(location.search).get('tab') || '').toLowerCase();
      if (TAB_KEYS.indexOf(t) >= 0) return t;
      var h = (location.hash || '').replace(/^#/, '').toLowerCase();
      if (TAB_KEYS.indexOf(h) >= 0) return h;
    } catch (e) { }
    return 'home';
  }
  function tabUrl(tab) {
    var u = new URL(location.href);
    if (tab === 'home') u.searchParams.delete('tab'); else u.searchParams.set('tab', tab);
    u.hash = '';
    return u.pathname + u.search;
  }
  function setTab(tab) {
    if (TAB_KEYS.indexOf(tab) < 0) tab = 'home';
    // 탭 전환은 history 항목을 새로 쌓지 않는다(페이지의 뒤로 가기 처리와 충돌 방지) — 주소만 바꿔 새로고침·로그인 복귀를 이어 준다.
    try { history.replaceState(history.state || null, '', tabUrl(tab)); } catch (e) { }
    showView(tab);
  }
  function updateTabbar() {
    var bar = $('pjTabbar');
    if (!bar) return;
    var links = bar.querySelectorAll('a[data-pjtab]');
    for (var i = 0; i < links.length; i++) {
      var on = links[i].getAttribute('data-pjtab') === state.tab;
      if (on) links[i].setAttribute('aria-current', 'page'); else links[i].removeAttribute('aria-current');
    }
  }
  function showView(tab) {
    state.tab = tab;
    var app = $('app'), result = $('result');
    var views = { popular: 'pjPopularView', library: 'pjLibView', my: 'pjMyView' };
    var ids = ['pjPopularView', 'pjLibView', 'pjMyView'];
    if (tab === 'home') {
      ids.forEach(function (id) { var v = $(id); if (v) v.hidden = true; });
      if (state.savedMain) {
        app.hidden = state.savedMain.appHidden;
        result.hidden = state.savedMain.resultHidden;
        state.savedMain = null;
      }
      document.body.classList.remove('pj-tab-view');
    } else {
      if (!state.savedMain) state.savedMain = { appHidden: app.hidden, resultHidden: result.hidden };
      app.hidden = true; result.hidden = true;
      ids.forEach(function (id) { var v = $(id); if (v) v.hidden = (id !== views[tab]); });
      document.body.classList.add('pj-tab-view');
      // 랜딩 CTA·결제 막대가 탭 화면 위에 남지 않게
      var d = $('dock'); if (d) { d.classList.remove('on'); d.setAttribute('aria-hidden', 'true'); }
      var pd = $('paydock'); if (pd) pd.classList.remove('on');
      if (tab === 'library') renderLibrary();
      if (tab === 'my') renderMy();
      try { window.scrollTo(0, 0); } catch (e) { }
    }
    updateTabbar();
  }

  /* ------------------------------ 카카오 로그인 바텀시트(몽실) ------------------------------ */
  function openSheet(reason) {
    if (loginOff()) return;   // KAKAO_LOGIN_ENABLED=0 — 로그인 시트를 열지 않는다
    var s = $('loginSheet');
    if (!s) return;
    state.lastFocus = document.activeElement;
    state.sheetReason = reason || 'manual';
    s.hidden = false;
    document.body.classList.add('pj-sheet-open');
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { s.classList.add('open'); });
    });
    var b = $('pjSheetKakao');
    if (b) { try { b.focus({ preventScroll: true }); } catch (e) { } }
  }
  function closeSheet(cooldown) {
    var s = $('loginSheet');
    if (!s || s.hidden) return;
    s.classList.remove('open');
    document.body.classList.remove('pj-sheet-open');
    setTimeout(function () { if (!s.classList.contains('open')) s.hidden = true; }, 300);
    if (cooldown !== false) { try { localStorage.setItem('pj_kakao_sheet_at', String(Date.now())); } catch (e) { } }
    try { if (state.lastFocus && state.lastFocus.focus) state.lastFocus.focus({ preventScroll: true }); } catch (e) { }
  }
  function sheetCooldownOver() {
    try {
      var t = +localStorage.getItem('pj_kakao_sheet_at') || 0;
      return (Date.now() - t) > SHEET_COOLDOWN_MS;
    } catch (e) { return true; }
  }
  function startKakaoLogin() {
    try { sessionStorage.setItem('pj_login_pending', '1'); } catch (e) { }
    var next = location.pathname + location.search + location.hash;
    location.href = API + '/api/auth/kakao/login?next=' + encodeURIComponent(next);
  }

  /* ------------------------------ 개인정보 보호 방식 시트 ------------------------------ */
  function openPrivacySheet() {
    if (loginOff()) return;
    var s = $('privacySheet');
    if (!s) return;
    s.hidden = false;
    requestAnimationFrame(function () { requestAnimationFrame(function () { s.classList.add('open'); }); });
  }
  function closePrivacySheet() {
    var s = $('privacySheet');
    if (!s || s.hidden) return;
    s.classList.remove('open');
    setTimeout(function () { if (!s.classList.contains('open')) s.hidden = true; }, 300);
  }

  /* ------------------------------ 보관함 화면 ------------------------------ */
  function countByDeliverable(items) {
    var c = { all: items.length, screen: 0, pdf: 0, free: 0 };
    items.forEach(function (i) {
      if (i.deliverable === 'screen') c.screen++;
      else if (i.deliverable === 'pdf') c.pdf++;
      else c.free++;
    });
    return c;
  }
  function tagLine(it) {
    var parts = [];
    parts.push(TOPIC_LABEL[it.topic] || it.topicLabel || '풀이');
    if (it.amount) parts.push(won(it.amount));
    return parts.join(' · ');
  }
  function metaLine(it, isGuest) {
    var kindTxt = it.deliverable === 'screen' ? '화면' : (it.deliverable === 'free' ? '무료' : 'PDF' + (it.pagesLabel ? ' ' + it.pagesLabel : ''));
    var s = kindTxt;
    if (it._back) s += ' · 창을 닫으면 지워져요';
    if (it.savedAt) s += ' · ' + fmtDate(it.savedAt);
    if (it.reason === 'expired') s += ' · 보관 기간이 지난 풀이';
    else if (it.reason === 'refunded') s += ' · 환불된 풀이';
    else if (it.reason === 'preparing') s += ' · 만드는 중';
    return s;
  }
  function goLabel(it) {
    if (it.reason === 'expired') return '기간 만료';
    if (it.reason === 'refunded') return '환불됨';
    if (it.reason === 'preparing') return '만드는 중';
    if (it.reason === 'pending') return '결제 대기';
    if (it.deliverable === 'pdf') return '다시 열기';
    return '이어 보기';
  }
  function buildCard(it, isGuest) {
    var li = el('li');
    var off = !it.openable || !!it.reason;
    var btn = el('button', 'pj-card' + (off ? ' is-off' : ''));
    btn.type = 'button';
    btn.setAttribute('data-pj-item', String(it.id == null ? '' : it.id));
    btn.setAttribute('data-pj-topic', it.topic || '');
    btn.appendChild(el('span', 'pj-ic ' + (TOPIC_CLS[it.topic] || 't7'), TOPIC_IC[it.topic] || '풀이'));
    var cb = el('span', 'pj-cb');
    cb.appendChild(el('span', 'pj-tg', tagLine(it)));
    cb.appendChild(el('strong', null, it.title || '내 풀이'));
    cb.appendChild(el('em', null, metaLine(it, isGuest)));
    btn.appendChild(cb);
    var go = el('span', 'pj-go' + (off ? ' off' : ''), goLabel(it));
    if (!off) go.appendChild(svgUse('pj-ic-chev'));
    btn.appendChild(go);
    btn.addEventListener('click', function () { openCard(it, isGuest); });
    li.appendChild(btn);
    return li;
  }
  function openCard(it, isGuest) {
    if (it._back) { setTab('home'); try { window.__pjBackOpen(it._back); } catch (e) { } return; }
    if (it.reason === 'expired') { toast('보관 기간이 지난 풀이예요. 새로 풀이를 봐 주세요.'); return; }
    if (it.reason === 'refunded') { toast('환불된 풀이예요.'); return; }
    if (it.reason === 'preparing') { toast('아직 만드는 중이에요. 잠시 뒤 다시 열어 주세요.'); return; }
    if (it.reason === 'pending') { toast('아직 결제가 끝나지 않았어요.'); return; }
    if (isGuest) {
      // 비회원: 8자리 풀이 번호로 기존 조회 API 그대로 확인
      if (!it._code) { toast('풀이 번호를 찾지 못했어요.'); return; }
      fetchJSON('/api/latpeed/lookup', { method: 'POST', body: { code: it._code, open: 1 } }).then(function (res) {
        var j = res.body || {};
        var url = j.resultUrl || j.screenUrl || j.pdfUrl || '';
        if (res.ok && url) { window.location.href = url; return; }
        toast(j.message || '지금은 결과를 열 수 없어요. 잠시 뒤 다시 시도해 주세요.');
      }).catch(function () { toast('결과를 확인하지 못했어요. 잠시 뒤 다시 시도해 주세요.'); });
      return;
    }
    if (it.openPath) {
      window.location.href = API + it.openPath;
      return;
    }
    if (it.deliverable === 'free') {
      fetchJSON('/api/library/' + it.id).then(function (res) {
        if (res.ok && res.body && res.body.reading) {
          toast('무료 풀이 요약이에요. 다시 보기는 다음 단계에서 열려요.');
        } else toast(errMsg(res, '풀이를 열지 못했어요.'));
      });
      return;
    }
    toast('풀이를 열지 못했어요.');
  }
  function renderLibrary() {
    var logged = !!state.me;
    var bar = $('pjLibLoginBar'); if (bar) bar.hidden = logged || loginOff();
    var sec = $('pjLibSecLabel'); if (sec) sec.textContent = logged ? '내 풀이' : '최근 본 풀이';
    var tag = $('pjLibStoreTag'); if (tag) tag.textContent = logged ? '내 보관함' : '이 기기에 저장됨';

    var all = backItems().concat(logged ? (state.items || []) : guestAsItems());
    var counts = countByDeliverable(all);
    var chips = $('pjLibChips');
    if (chips) {
      var btns = chips.querySelectorAll('button[data-pjfilter]');
      for (var i = 0; i < btns.length; i++) {
        var f = btns[i].getAttribute('data-pjfilter');
        var cN = counts[f] || 0;
        btns[i].textContent = (f === 'all' ? '전체' : f === 'screen' ? '화면' : f === 'pdf' ? 'PDF' : '무료') + (cN > 0 ? ' ' + cN : '');
        btns[i].setAttribute('aria-pressed', f === state.filter ? 'true' : 'false');
      }
    }
    var list = all.filter(function (it) { return state.filter === 'all' || it.deliverable === state.filter; });
    var ul = $('pjLibCards');
    if (ul) {
      ul.textContent = '';
      if (!list.length) {
        var li = el('li');
        var box = el('div', 'pj-empty');
        var msg = logged
          ? (state.items === null ? '보관함을 불러오는 중이에요…' : '아직 보관함에 담긴 풀이가 없어요. 예전 주문을 연결해 보세요.')
          : '아직 본 풀이가 없어요. 무료 풀이를 보면 창을 닫을 때까지 여기서 다시 열 수 있어요.';
        box.appendChild(el('p', null, msg));
        var go = el('button', 'pj-freebtn', '무료로 내 사주 보기');
        go.type = 'button';
        go.addEventListener('click', function () { setTab('home'); var g = $('heroGo2') || $('heroGo'); if (g) { try { g.click(); } catch (e) { } } });
        box.appendChild(go);
        li.appendChild(box);
        ul.appendChild(li);
      } else {
        list.forEach(function (it) { ul.appendChild(buildCard(it, !logged)); });
      }
    }
    // claim 폼: 로그인 상태에서만 보낼 수 있음 + 저장 체크박스는 로그인 & 출생 정보 없음일 때만
    var ckRow = $('pjClaimSaveRow');
    if (ckRow) ckRow.hidden = !(logged && !state.birth);
    var claimBtn = $('pjClaimCodeBtn'); if (claimBtn) claimBtn.disabled = !logged;
    var claimBtn2 = $('pjClaimEmailBtn'); if (claimBtn2) claimBtn2.disabled = !logged;
    var msg = $('pjClaimMsg');
    if (msg && !logged && !msg.textContent && !loginOff()) msg.textContent = '카카오로 로그인한 뒤 예전 주문을 연결할 수 있어요.';
    var claimForm = $('pjClaimForm'); if (claimForm) claimForm.hidden = loginOff();
  }
  function setClaimMsg(text, cls) {
    var m = $('pjClaimMsg');
    if (!m) return;
    m.textContent = text || '';
    m.className = 'pj-cmsg' + (cls ? ' ' + cls : '');
    if (!text) m.className = 'pj-cmsg';
  }
  function skipText(reason) {
    if (reason === 'not_found') return '번호를 찾을 수 없어요. 다시 확인해 주세요.';
    if (reason === 'already_claimed') return '이미 다른 계정에 연결된 풀이예요.';
    if (reason === 'not_paid') return '아직 결제가 끝나지 않은 번호예요.';
    if (reason === 'invalid') return '번호를 다시 확인해 주세요.';
    if (reason === 'email_mismatch') return '번호와 결제할 때 적은 이메일이 일치하지 않아요.';
    return '연결하지 못했어요. 다시 확인해 주세요.';
  }
  function afterClaimSuccess(n, how) {
    setClaimMsg(n + '개의 풀이를 보관함에 담았어요.', 'ok');
    toast(n + '개의 풀이를 ' + (how || '') + ' 보관함에 담았어요');
    return loadLibrary().then(function () { renderLibrary(); });
  }
  function doClaimCode() {
    if (state.claimBusy) return;
    if (!state.me) { openSheet('claim'); setClaimMsg('카카오로 로그인한 뒤 연결할 수 있어요.', 'err'); return; }
    var v = ($('pjClaimCode') && $('pjClaimCode').value || '').trim();
    var em = ($('pjClaimEmail') && $('pjClaimEmail').value || '').trim();
    if (!em) { setClaimMsg('결제할 때 적은 이메일을 함께 넣어 주세요.', 'err'); return; }
    if (!v) { setClaimMsg('풀이 번호나 주문번호를 넣어 주세요.', 'err'); return; }
    var compact = v.replace(/[\s-]/g, '');
    // [#25895] 번호·주문번호만으로는 남의 풀이를 담지 못하게 결제 이메일을 함께 보낸다
    var body = /^[A-Za-z0-9]{8}$/.test(compact) ? { code: v, email: em } : { orderNo: v, email: em };
    state.claimBusy = true;
    setClaimMsg('연결하는 중이에요…', '');
    fetchJSON('/api/library/claim', { method: 'POST', body: body }).then(function (res) {
      state.claimBusy = false;
      if (res.ok && res.body && res.body.claimed && res.body.claimed.length) {
        var doneCodes = res.body.claimed.map(function (c) { return String(c.code || (body.code || '')).toUpperCase(); });
        var left = readGuest().filter(function (x) { return doneCodes.indexOf(String(x.code || '').toUpperCase()) < 0; });
        writeGuest(left);
        if ($('pjClaimCode')) $('pjClaimCode').value = '';
        afterClaimSuccess(res.body.claimed.length, '번호로');
        return;
      }
      if (res.body && res.body.skipped && res.body.skipped.length) {
        setClaimMsg(skipText(res.body.skipped[0].reason), 'err');
        return;
      }
      setClaimMsg(errMsg(res, '연결하지 못했어요. 다시 확인해 주세요.'), 'err');
    }).catch(function () {
      state.claimBusy = false;
      setClaimMsg('연결하지 못했어요. 잠시 뒤 다시 시도해 주세요.', 'err');
    });
  }
  function doClaimEmail() {
    if (state.claimBusy) return;
    if (!state.me) { openSheet('claim'); setClaimMsg('카카오로 로그인한 뒤 연결할 수 있어요.', 'err'); return; }
    var email = ($('pjClaimEmail') && $('pjClaimEmail').value || '').trim();
    var name = ($('pjClaimName') && $('pjClaimName').value || '').trim();
    var birth = toDateYMD($('pjClaimBirth') && $('pjClaimBirth').value || '');
    if (!email || !name || !birth) { setClaimMsg('이메일·이름·생년월일을 모두 넣어 주세요.', 'err'); return; }
    state.claimBusy = true;
    setClaimMsg('이메일로 찾는 중이에요…', '');
    fetchJSON('/api/library/claim', { method: 'POST', body: { email: email, name: name, birth: birth } }).then(function (res) {
      state.claimBusy = false;
      if (res.ok && res.body && res.body.claimed && res.body.claimed.length) {
        var n = res.body.claimed.length;
        var saveCk = $('pjClaimSaveBirth');
        var saveRow = $('pjClaimSaveRow');
        if (saveCk && saveCk.checked && !state.birth && !(saveRow && saveRow.hidden)) {
          putBirthProfile({ birthName: name, birthDate: birth, isLunar: false, isLeap: false, birthTime: null, timeUnknown: true, gender: null, birthCity: null })
            .then(function (ok) { if (ok === true) { renderLibrary(); renderMy(); applyBirthPrefill(); } });
        }
        afterClaimSuccess(n, '이메일로');
        return;
      }
      if (res.body && res.body.skipped && res.body.skipped.length) {
        setClaimMsg(skipText(res.body.skipped[0].reason), 'err');
        return;
      }
      setClaimMsg(errMsg(res, '주문 정보가 일치하지 않아요. 이메일·이름·생년월일을 확인해 주세요.'), 'err');
    }).catch(function () {
      state.claimBusy = false;
      setClaimMsg('연결하지 못했어요. 잠시 뒤 다시 시도해 주세요.', 'err');
    });
  }

  /* ------------------------------ 마이 화면 · 출생 정보 ------------------------------ */
  function cityList() {
    var xp = $('xp'), out = [];
    try {
      if (xp && xp.options) {
        for (var i = 0; i < xp.options.length; i++) {
          var t = String(xp.options[i].textContent || '').trim();
          if (t && t !== '도시 선택' && out.indexOf(t) < 0) out.push(t);
        }
      }
    } catch (e) { }
    return out.length ? out : FALLBACK_CITIES.slice();
  }
  function ensureCityOptions(selected) {
    var sel = $('pjBirthCity');
    if (!sel) return;
    var names = cityList();
    if (selected && names.indexOf(selected) < 0) names.push(selected);
    var cur = sel.value;
    sel.textContent = '';
    var blank = el('option', null, '도시를 골라 주세요'); blank.value = '';
    sel.appendChild(blank);
    names.forEach(function (n) { var o = el('option', null, n); o.value = n; sel.appendChild(o); });
    sel.value = selected != null ? selected : cur || '';
  }
  function birthSummary(p) {
    try {
      var ymd = p.birthDate.split('-');
      var s = (+ymd[0]) + '년 ' + (+ymd[1]) + '월 ' + (+ymd[2]) + '일 (' + (p.isLunar ? ('음력' + (p.isLeap ? ' 윤달' : '')) : '양력') + ')';
      if (p.timeUnknown || !p.birthTime) s += ' · 시각 모름'; else s += ' · ' + koTime(p.birthTime);
      s += p.gender ? (' · ' + (p.gender === 'male' ? '남성' : '여성')) : ' · 성별 미선택';
      if (p.birthCity) s += ' · ' + p.birthCity;
      return s;
    } catch (e) { return ''; }
  }
  function renderBirthCard() {
    var card = $('pjBirthCard');
    if (!card) return;
    if (!state.me) { card.hidden = true; return; }
    card.hidden = false;
    var p = state.birth;
    var status = $('pjBirthStatus');
    if (status) status.textContent = p
      ? ('저장됨 · ' + birthSummary(p) + '. 모든 풀이에서 자동으로 채워요.' + (p.gender ? '' : ' 성별을 고르고 저장하면 다음부터 성별도 자동으로 채워요.'))
      : '한 번 저장하면 재물·인연·연애·일·임신·신년 풀이에서 생년월일·시간·성별·지역을 자동으로 채워 드려요.';
    var del = $('pjBirthDelBtn'); if (del) del.hidden = !p;
    var nameI = $('pjBirthName'), yI = $('pjBirthY'), mI = $('pjBirthM'), dI = $('pjBirthD');
    var tI = $('pjBirthTime'), uI = $('pjBirthUnknown');
    if (nameI) nameI.value = p && p.birthName ? p.birthName : '';
    var ymd = p && p.birthDate ? p.birthDate.split('-') : ['', '', ''];
    if (yI) yI.value = ymd[0] || '';
    if (mI) mI.value = ymd[1] ? String(+ymd[1]) : '';
    if (dI) dI.value = ymd[2] ? String(+ymd[2]) : '';
    setSeg($('pjBirthCal'), 'data-cal', p && p.isLunar ? 'lunar' : 'solar');
    var leapRow = $('pjBirthLeapRow'); if (leapRow) leapRow.hidden = !(p && p.isLunar);
    var leap = $('pjBirthLeap'); if (leap) leap.checked = !!(p && p.isLeap);
    if (tI) { tI.value = p && p.birthTime ? koTime(p.birthTime) : ''; tI.disabled = !!(p && p.timeUnknown); }
    if (uI) uI.checked = !!(p && p.timeUnknown);
    setSeg($('pjBirthGender'), 'data-sex', p && p.gender ? p.gender : '');
    ensureCityOptions(p && p.birthCity ? p.birthCity : '');
    var msg = $('pjBirthMsg'); if (msg) { msg.textContent = ''; msg.className = 'pj-cmsg'; }
  }
  function setSeg(box, attr, val) {
    if (!box) return;
    var bs = box.querySelectorAll('button');
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute('aria-pressed', bs[i].getAttribute(attr) === val ? 'true' : 'false');
  }
  function segVal(box, attr) {
    if (!box) return '';
    var b = box.querySelector('button[aria-pressed="true"]');
    return b ? b.getAttribute(attr) : '';
  }
  function renderMy() {
    var logged = !!state.me;
    var g = $('pjMyGuest'), u = $('pjMyUser');
    if (g) g.hidden = logged || loginOff();
    var lc = $('pjMyLocal'); if (lc) lc.hidden = !loginOff();
    if (u) u.hidden = !logged;
    var af = $('pjAccountFoot'); if (af) af.hidden = !logged;   // 로그아웃·회원 탈퇴는 마이 맨 아래(로그인 상태에서만)
    if (logged) {
      var nick = $('pjMyNick'); if (nick) nick.textContent = (state.me.nickname || '회원') + '님';
      // [#25791] 프로필 사진은 받지 않는다 — 마이 아바타는 항상 몽실(cloud_dosa_transparent.png)
      var box = $('pjMyAvatar');
      if (box) {
        var mi = box.querySelector('img');
        if (!mi) { box.textContent = ''; mi = document.createElement('img'); mi.alt = '몽실'; box.appendChild(mi); }
        if (!/cloud_dosa_transparent\.png$/.test(mi.getAttribute('src') || '')) mi.src = 'assets/mongsil/cloud_dosa_transparent.png';
      }
    }
    renderBirthCard();
  }
  function putBirthProfile(body) {
    return fetchJSON('/api/auth/profile/birth', { method: 'PUT', body: body }).then(function (res) {
      if (res.ok && res.body && res.body.profile) { state.birth = res.body.profile; return true; }
      return res;   // 실패 시 응답 객체를 돌려줘 메시지 표시
    }).catch(function () { return false; });
  }
  function saveBirthFromMy() {
    var msg = $('pjBirthMsg');
    function say(t, cls) { if (msg) { msg.textContent = t; msg.className = 'pj-cmsg' + (cls ? ' ' + cls : ''); } }
    var y = ($('pjBirthY') && $('pjBirthY').value || '').trim();
    var mo = ($('pjBirthM') && $('pjBirthM').value || '').trim();
    var d = ($('pjBirthD') && $('pjBirthD').value || '').trim();
    if (!/^\d{4}$/.test(y) || !/^\d{1,2}$/.test(mo) || !/^\d{1,2}$/.test(d)) { say('생년월일을 년·월·일로 나눠 적어 주세요.', 'err'); return; }
    var birthDate = y + '-' + pad2(+mo) + '-' + pad2(+d);
    var lunar = segVal($('pjBirthCal'), 'data-cal') === 'lunar';
    var leap = lunar && !!($('pjBirthLeap') && $('pjBirthLeap').checked);
    var unknown = !!($('pjBirthUnknown') && $('pjBirthUnknown').checked);
    var tI = $('pjBirthTime');
    var t24 = unknown ? '' : to24(tI && tI.value || '');
    if (!unknown && tI && tI.value.trim() && !t24) { say("태어난 시각을 '오후 2:30' 또는 '14:30'처럼 적어 주세요.", 'err'); return; }
    var gender = segVal($('pjBirthGender'), 'data-sex') || null;
    var city = ($('pjBirthCity') && $('pjBirthCity').value || '').trim() || null;
    var name = ($('pjBirthName') && $('pjBirthName').value || '').trim() || null;
    var btn = $('pjBirthSaveBtn'); if (btn) btn.disabled = true;
    putBirthProfile({ birthName: name, birthDate: birthDate, isLunar: lunar, isLeap: leap, birthTime: t24 || null, timeUnknown: unknown || !t24, gender: gender, birthCity: city }).then(function (ok) {
      if (btn) btn.disabled = false;
      if (ok === true) {
        say('저장했어요. 모든 풀이에서 자동으로 채워 드려요.', 'ok');
        renderBirthCard();
        var m2 = $('pjBirthMsg'); if (m2) { m2.textContent = '저장했어요. 모든 풀이에서 자동으로 채워 드려요.'; m2.className = 'pj-cmsg ok'; }
        renderLibrary();
        applyBirthPrefill();
        toast('출생 정보를 저장했어요');
      } else {
        say(errMsg(ok, '저장하지 못했어요. 다시 확인해 주세요.'), 'err');
      }
    });
  }
  function deleteBirthFromMy() {
    var msg = $('pjBirthMsg');
    function say(t, cls) { if (msg) { msg.textContent = t; msg.className = 'pj-cmsg' + (cls ? ' ' + cls : ''); } }
    fetchJSON('/api/auth/profile/birth', { method: 'DELETE' }).then(function (res) {
      if (res.ok) {
        state.birth = null;
        renderBirthCard();
        var m2 = $('pjBirthMsg'); if (m2) { m2.textContent = '저장한 출생 정보를 지웠어요.'; m2.className = 'pj-cmsg ok'; }
        renderLibrary();
        ensureSaveProfileCheckbox();
        toast('저장한 출생 정보를 지웠어요');
      } else say(errMsg(res, '지우지 못했어요. 잠시 뒤 다시 시도해 주세요.'), 'err');
    }).catch(function () { say('지우지 못했어요. 잠시 뒤 다시 시도해 주세요.', 'err'); });
  }
  function doLogout() {
    fetchJSON('/api/auth/logout', { method: 'POST', body: {} }).then(function (res) {
      state.me = null; state.items = []; state.birth = null;
      renderWho(); renderMy(); renderLibrary(); ensureSaveProfileCheckbox();
      toast('로그아웃했어요');
    }).catch(function () { toast('로그아웃하지 못했어요. 잠시 뒤 다시 시도해 주세요.'); });
  }
  function openUnlinkModal() {
    var m = $('pjUnlinkModal');
    if (!m || !state.me) return;
    state.lastUnlinkFocus = document.activeElement;
    m.hidden = false;
    requestAnimationFrame(function () { requestAnimationFrame(function () { m.classList.add('open'); }); });
    var cb = $('pjUnlinkCancel'); if (cb) { try { cb.focus({ preventScroll: true }); } catch (e) { } }
  }
  function closeUnlinkModal() {
    var m = $('pjUnlinkModal');
    if (!m || m.hidden) return;
    m.classList.remove('open');
    setTimeout(function () { if (!m.classList.contains('open')) m.hidden = true; }, 240);
    try { if (state.lastUnlinkFocus && state.lastUnlinkFocus.focus) state.lastUnlinkFocus.focus({ preventScroll: true }); } catch (e) { }
  }
  // 회원 탈퇴(카카오 연결 끊기) — 확인 모달에서 [회원 탈퇴하기]를 누른 뒤에만 실행한다.
  function doUnlink() {
    var btn = $('pjUnlinkConfirm');
    if (btn) btn.disabled = true;
    fetchJSON('/api/auth/unlink', { method: 'POST', body: {} }).then(function (res) {
      if (btn) btn.disabled = false;
      closeUnlinkModal();
      if (res.ok) {
        state.me = null; state.items = []; state.birth = null;
        renderWho(); renderMy(); renderLibrary(); ensureSaveProfileCheckbox();
        toast('카카오 연동을 해제했어요. 계정 정보를 삭제했어요.');
      } else toast(errMsg(res, '연결을 끊지 못했어요. 잠시 뒤 다시 시도해 주세요.'));
    }).catch(function () { if (btn) btn.disabled = false; toast('연결을 끊지 못했어요. 잠시 뒤 다시 시도해 주세요.'); });
  }

  /* ------------------------------ 출생 정보 자동 입력(Auto-Prefill) ------------------------------ */
  function applyBirthPrefill() {
    if (!state.me || !state.birth) return;
    fillMainForm(state.birth);
    fillNyForm(state.birth);
    fillTdForm(state.birth);
  }
  // 주제 버튼을 누르면 페이지가 Rst()로 이름·성별 표시만 지운다(날짜는 남음) → 그 부분만 다시 채운다.
  function refillAfterTopic() {
    if (!state.me || !state.birth) return;
    var p = state.birth;
    var xy = $('xy');
    if (!xy) return;
    var hasDate = !!(xy.value || ($('xm') && $('xm').value) || ($('xd') && $('xd').value));
    if (hasDate) {
      if (p.birthName) {
        var xn = $('xn'); if (xn && !xn.value) xn.value = p.birthName;
        var nm = $('nm'); if (nm && !nm.value) nm.value = p.birthName;
      }
      if (p.gender === 'male' || p.gender === 'female') {
        var on = document.querySelector('#xs button[aria-pressed="true"]');
        if (!on) {
          if ($('mal')) $('mal').checked = p.gender === 'male';
          if ($('fem')) $('fem').checked = p.gender === 'female';
          var xsb = document.querySelectorAll('#xs button');
          for (var j = 0; j < xsb.length; j++) xsb[j].setAttribute('aria-pressed', String((xsb[j].textContent || '').trim() === '남성') === String(p.gender === 'male'));
          var xe = $('xserr'); if (xe) xe.hidden = true;
        }
      }
    } else {
      fillMainForm(p);
    }
    fillNyForm(p);
    fillTdForm(p);
  }
  function setIfEmpty(e, v) { if (e && !e.value) e.value = v; }

  function fillMainForm(p) {
    try {
      var xy = $('xy'), xm = $('xm'), xd = $('xd');
      if (!xy || !xm || !xd) return false;
      if (!$('step') || !$('step').contains(xy)) return false;
      if (xy.value || xm.value || xd.value) return false;   // 이미 적은 값은 덮지 않는다
      var ymd = String(p.birthDate || '').split('-');
      if (ymd.length !== 3) return false;
      var lunar = !!p.isLunar;
      xy.value = ymd[0]; xm.value = ymd[1]; xd.value = ymd[2];
      if ($('lun')) $('lun').checked = lunar;
      if ($('sol')) $('sol').checked = !lunar;
      try {
        var xcb = document.querySelectorAll('#xc button');
        for (var i = 0; i < xcb.length; i++) xcb[i].setAttribute('aria-pressed', String((xcb[i].textContent || '').trim() === '음력') === String(lunar));
      } catch (e) { }
      if ($('xl')) $('xl').hidden = !lunar;
      if ($('xlhint')) $('xlhint').hidden = !lunar;
      if ($('xk')) $('xk').checked = lunar && !!p.isLeap;
      [xy, xm, xd].forEach(function (e) { disp(e, 'input'); disp(e, 'change'); });
      try { if (window.__bdGuardX) { if (window.__bdGuardX.sync) window.__bdGuardX.sync(); if (window.__bdGuardX.clamp) window.__bdGuardX.clamp(); } } catch (e) { }
      if (p.gender === 'male' || p.gender === 'female') {
        if ($('mal')) $('mal').checked = p.gender === 'male';
        if ($('fem')) $('fem').checked = p.gender === 'female';
        try {
          var xsb = document.querySelectorAll('#xs button');
          for (var j = 0; j < xsb.length; j++) xsb[j].setAttribute('aria-pressed', String((xsb[j].textContent || '').trim() === '남성') === String(p.gender === 'male'));
        } catch (e) { }
        var xe = $('xserr'); if (xe) xe.hidden = true;
      }
      // 태어난 시각
      var xu = $('xu'), xti = $('xti'), xt = $('xt'), tt = $('tt');
      if (xu) {
        var unk = !!p.timeUnknown || !p.birthTime;
        if (xu.checked !== unk) { xu.checked = unk; disp(xu, 'change'); }
        if (!unk && p.birthTime) {
          if (xti) { xti.disabled = false; xti.value = koTime(p.birthTime); disp(xti, 'input'); disp(xti, 'change'); }
          if (tt) tt.value = p.birthTime;
          if (xt) xt.value = koTime(p.birthTime);
        }
      }
      // 태어난 도시
      if (p.birthCity) {
        var xp = $('xp'), xpq = $('xpq');
        if (xp && xp.options) {
          var found = null;
          for (var k = 0; k < xp.options.length; k++) {
            var o = xp.options[k];
            var ot = String(o.textContent || '').trim();
            if (!o.value) continue;
            if (ot === p.birthCity || ot.indexOf(p.birthCity) === 0 || p.birthCity.indexOf(ot) === 0) { found = o; break; }
          }
          if (found) {
            xp.value = found.value; disp(xp, 'change');
            if (xpq) xpq.value = String(found.textContent || '').trim();
            var ck = $('xpck'); if (ck) ck.hidden = false;
            var ph = $('xph'); if (ph) ph.textContent = '✓ ' + String(found.textContent || '').trim() + ' 선택됨 · 이 도시 기준으로 시각을 맞춰요';
          }
        }
      }
      // 이름(비었을 때만)
      if (p.birthName) setIfEmpty($('xn'), p.birthName);
      try { var nm = $('nm'); if (p.birthName) setIfEmpty(nm, p.birthName); } catch (e) { }
      return true;
    } catch (e) { return false; }
  }

  function fillNyForm(p) {
    try {
      var y = $('nyY'), m = $('nyM'), d = $('nyD');
      if (!y || !m || !d) return false;
      if (y.value || m.value || d.value) return false;
      var ymd = String(p.birthDate || '').split('-');
      if (ymd.length !== 3) return false;
      var lunar = !!p.isLunar;
      y.value = ymd[0]; m.value = ymd[1]; d.value = ymd[2];
      try {
        var nb = document.querySelectorAll('#nyCal button');
        for (var i = 0; i < nb.length; i++) nb[i].setAttribute('aria-pressed', String(nb[i].getAttribute('data-v') === 'lun') === String(lunar));
      } catch (e) { }
      var lr = $('nyLeapRow'); if (lr) lr.hidden = !lunar;
      if ($('nyLeap')) $('nyLeap').checked = lunar && !!p.isLeap;
      [y, m, d].forEach(function (e) { disp(e, 'input'); disp(e, 'change'); });
      try { if (window.__bdGuardNY) { if (window.__bdGuardNY.sync) window.__bdGuardNY.sync(); if (window.__bdGuardNY.clamp) window.__bdGuardNY.clamp(); } } catch (e) { }
      var nyU = $('nyU'), nyTi = $('nyTi'), nyT = $('nyT');
      if (nyU) {
        var unk = !!p.timeUnknown || !p.birthTime;
        if (nyU.checked !== unk) { nyU.checked = unk; disp(nyU, 'change'); }
        if (!unk && p.birthTime) {
          if (nyTi) { nyTi.disabled = false; nyTi.value = koTime(p.birthTime); disp(nyTi, 'input'); disp(nyTi, 'change'); }
          if (nyT) nyT.value = koTime(p.birthTime);
        }
      }
      return true;
    } catch (e) { return false; }
  }

  function fillTdForm(p) {
    try {
      var y = $('tdY'), m = $('tdM'), d = $('tdD');
      if (!y || !m || !d) return false;
      if (y.value || m.value || d.value) return false;
      var ymd = String(p.birthDate || '').split('-');
      if (ymd.length !== 3) return false;
      var lunar = !!p.isLunar;
      y.value = ymd[0]; m.value = ymd[1]; d.value = ymd[2];
      try {
        var tb = document.querySelectorAll('#tdCal button');
        for (var i = 0; i < tb.length; i++) tb[i].setAttribute('aria-pressed', String(tb[i].getAttribute('data-v') === 'lun') === String(lunar));
      } catch (e) { }
      var lr = $('tdLeapRow'); if (lr) lr.hidden = !lunar;
      if ($('tdLeap')) $('tdLeap').checked = lunar && !!p.isLeap;
      [y, m, d].forEach(function (e) { disp(e, 'input'); disp(e, 'change'); });
      return true;
    } catch (e) { return false; }
  }

  /* ---------- 무료 풀이 제출 폼: '내 계정에 저장해 두고 다음엔 자동 입력하기' ---------- */
  function ensureSaveProfileCheckbox() {
    var step = $('step');
    var row = $('pjSaveProfileRow');
    if (!step) { if (row) row.remove(); return; }
    var want = !!state.me && !state.birth;
    var cta = step.querySelector('.gcta[data-go]');
    if (!want || !cta) { if (row) row.remove(); return; }
    if (row) return;
    var label = el('label', 'pj-saveck');
    label.id = 'pjSaveProfileRow';
    var ck = document.createElement('input');
    ck.type = 'checkbox'; ck.id = 'pjSaveProfileCk'; ck.checked = false;  // [#25895] 기본 꺼짐 — 손님이 직접 고를 때만 저장
    label.appendChild(ck);
    label.appendChild(document.createTextNode('내 계정에 저장해 두고 다음엔 자동 입력하기'));
    cta.parentNode.insertBefore(label, cta);
  }
  function readMainFormProfile() {
    try {
      var y = ($('xy') && $('xy').value || '').trim();
      var m = ($('xm') && $('xm').value || '').trim();
      var d = ($('xd') && $('xd').value || '').trim();
      if (!/^\d{4}$/.test(y) || !/^\d{1,2}$/.test(m) || !/^\d{1,2}$/.test(d)) return null;
      var lunar = false, on = document.querySelector('#xc button[aria-pressed="true"]');
      if (on) lunar = String(on.textContent || '').trim() === '음력';
      var leap = lunar && !!($('xk') && $('xk').checked);
      var sex = ($('mal') && $('mal').checked) ? 'male' : (($('fem') && $('fem').checked) ? 'female' : null);
      var xu = !!($('xu') && $('xu').checked);
      var t24 = xu ? '' : to24(($('xti') && $('xti').value) || ($('tt') && $('tt').value) || ($('xt') && $('xt').value) || '');
      var city = ($('xpq') && $('xpq').value || '').trim();
      var name = ($('xn') && $('xn').value || '').trim();
      return { birthName: name || null, birthDate: y + '-' + pad2(+m) + '-' + pad2(+d), isLunar: lunar, isLeap: leap, birthTime: t24 || null, timeUnknown: xu || !t24, gender: sex, birthCity: city || null };
    } catch (e) { return null; }
  }
  function maybeSaveProfileOnSubmit() {
    if (!state.me || state.birth) return;
    var ck = $('pjSaveProfileCk');
    if (!ck || !ck.checked) return;
    var prof = readMainFormProfile();
    if (!prof) return;
    putBirthProfile(prof).then(function (ok) {
      if (ok === true) {
        toast('출생 정보를 계정에 저장했어요. 다음엔 자동으로 채워요');
        ensureSaveProfileCheckbox();
        if (state.tab === 'my') renderMy();
      }
    });
  }

  /* ---------- 결과 하단: 보관함에 담기 ---------- */
  function ensureResultFoot() {
    var res = $('result');
    if (!res) return;
    if ($('pjResultFoot')) {
      footPlace(); footSync();
      return;
    }
    var foot = el('div', 'pj-resultfoot');
    foot.id = 'pjResultFoot';
    var keep = el('p', 'pj-keep', resultFootKeepText()); keep.id = 'pjResultKeep';
    foot.appendChild(keep);
    var btn = el('button', 'pj-kakao block', footLabel());
    btn.type = 'button'; btn.id = 'pjSaveBtn';
    btn.appendChild(svgUse('pj-ic-lib'));
    foot.appendChild(btn);
    res.appendChild(foot);
    footPlace(); footSync();
    btn.addEventListener('click', function () {
      if (!state.me) {
        ensureGuestDraftCode();
        if (loginOff()) { toast('보관함에 담았어요'); return; }
        openSheet('save');
        return;
      }
      var code = ensureGuestDraftCode();
      if (!code && !state.birth) { setTab('my'); return; }
      if (!code) { toast('담을 풀이 번호를 찾지 못했어요. 이 기기에서 본 풀이가 있으면 보관함에서 연결해 주세요.'); return; }
      // [#25895] 번호만으로 담지 않는다 — 보관함에서 결제할 때 적은 이메일을 확인한 뒤 담는다
      if ($('pjClaimCode')) $('pjClaimCode').value = code;
      setTab('library');
      setClaimMsg('결제할 때 적은 이메일을 넣고 [번호로 연결하기]를 눌러 주세요.', '');
      var emI = $('pjClaimEmail'); if (emI) { try { emI.focus(); } catch (e) { } }
    });
  }

  /* ---------- 로그인 직후: 비회원 풀이 번호를 자동으로 담지 않는다(결제 이메일 확인 필수 · #25895) ----------
     이 기기에서 보던 풀이 번호를 claim 칸에 미리 채워 두기만 하고, 결제 이메일과 함께 연결하게 안내한다. */
  function autoClaimGuest() {
    if (!state.me) return Promise.resolve();
    var g = readGuest();
    var codes = g.map(function (x) { return String(x.code || '').toUpperCase(); }).filter(function (c) { return /^[A-Z0-9]{8}$/.test(c); });
    if (!codes.length) return Promise.resolve();
    var ci = $('pjClaimCode'); if (ci && !ci.value) ci.value = codes[0];
    var msg = $('pjClaimMsg');
    if (msg && (!msg.textContent || msg.textContent.indexOf('카카오로 로그인한 뒤') >= 0)) {
      msg.textContent = '예전에 이 기기에서 본 풀이가 있어요. 결제할 때 적은 이메일을 넣고 [번호로 연결하기]를 눌러 주세요.';
      msg.className = 'pj-cmsg';
    }
    return Promise.resolve();
  }
  function handleLoginPending() {
    var pending = false;
    try {
      if (sessionStorage.getItem('pj_login_pending') === '1') {
        sessionStorage.removeItem('pj_login_pending');
        pending = true;
      }
    } catch (e) { }
    if (pending) {
      try { if (window.PJEV) window.PJEV(state.me ? 'login_ok' : 'login_no'); } catch (e) { }
      if (state.me) toast('카카오로 로그인했어요 · ' + (state.me.nickname || '') + '님');
      else toast('로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요.');
      /* 2026-12-26 night P0: 로그인 복귀(성공·취소·뒤로 가기 모두) → 묻지 않고 보던 결과를 바로 펴고 보던 자리로 */
      try { if (typeof window.__pjAutoRestore === 'function') window.__pjAutoRestore(); } catch (e) { }
    }
    return Promise.resolve(!!state.me);
  }
  function cleanupLoginQuery() {
    try {
      var q = new URLSearchParams(location.search);
      if (q.get('login') === 'error') {
        toast('카카오 로그인에 실패했어요. 다시 시도해 주세요.');
        q.delete('login'); q.delete('reason');
        var s = q.toString();
        history.replaceState(history.state || null, '', location.pathname + (s ? '?' + s : '') + location.hash);
      }
    } catch (e) { }
  }

  /* ------------------------------ [#26382][#26394] 마이 출생 정보 폼: 자동 넘김 · 시각 자동 변환 ------------------------------
     홈 무료 풀이 폼(index.html)과 같은 동작 —
       · 년(4자리) → 월, 월(2자리) → 일, 일(2자리 · 첫 자리가 4~9면 바로) → 태어난 시각
       · 빈 칸(또는 맨 앞)에서 Backspace → 직전 칸(일→월→년)으로 복귀
       · 태어난 시각 1350 → 오후 1:50 (index.html 의 normTime24·koTime 을 그대로 재사용, 없으면 같은 규칙 사본) */
  function birthTime24(raw) {
    try { if (typeof window.normTime24 === 'function') { var r = window.normTime24(raw); return r == null ? '' : String(r); } } catch (e) { }
    var t = String(raw || '').trim();
    if (!t) return '';
    var ap = '';
    var am = t.match(/^(오전|오후|am|pm)\s*/i);
    if (am) { ap = am[1]; t = t.slice(am[0].length).trim(); }
    t = t.replace(/[時]/g, ':').replace(/시\s*/g, ':').replace(/분/g, '').replace(/[^0-9:]/g, '');
    if (!t) return '';
    var a = t.split(':').filter(function (x, i) { return i < 2; });
    if (a.length === 1) {
      if (t.length === 3) a = [t.slice(0, 1), t.slice(1)];
      else if (t.length === 4) a = [t.slice(0, 2), t.slice(2)];
      else if (t.length <= 2) a = [t, '0'];
      else return '';
    }
    var h = +a[0], mi = (a[1] === '' || a[1] === undefined) ? 0 : +a[1];
    if (ap) { if (/오후|pm/i.test(ap)) { if (h < 12) h += 12; } else { if (h === 12) h = 0; } }
    if (!(h >= 0 && h <= 23 && mi >= 0 && mi <= 59)) return '';
    return (h < 10 ? '0' : '') + h + ':' + (mi < 10 ? '0' : '') + mi;
  }
  function birthTimeKo(raw) {
    var t24 = birthTime24(raw);
    if (!t24) return '';
    try { if (typeof window.koTime === 'function') { var k = window.koTime(t24); if (k) return String(k); } } catch (e) { }
    return koTime(t24);
  }
  function bindBirthTimeAuto() {
    var tI = $('pjBirthTime');
    if (!tI || tI.dataset.pjTauto) return;
    tI.dataset.pjTauto = '1';
    function conv() {
      if (tI.disabled) return;
      var raw = String(tI.value || '').trim();
      if (!raw) return;
      var ko = birthTimeKo(raw);
      if (ko) tI.value = ko;
    }
    tI.addEventListener('input', function () {
      var raw = String(tI.value || '').trim();
      if (/^\d{4}$/.test(raw)) conv();        // 4자리(1350 · 0930 · 0000 · 1200) → 바로 오후 1:50 …
      // 3자리(930)는 타이핑 중에는 바꾸지 않는다(4자리 1350 을 치는 도중 135 → 오전 1:35 로 바뀌는 것 방지) — blur 때 변환
    });
    tI.addEventListener('blur', conv);         // 3자리 · 그 밖의 입력도 칸을 나가면 홈 폼 표기로
  }
  function bindBirthAutoAdvance() {
    var yI = $('pjBirthY'), mI = $('pjBirthM'), dI = $('pjBirthD'), tI = $('pjBirthTime');
    if (!yI || !mI || !dI) return;
    function focusNext(el) {
      if (!el || el.disabled) return;          // '태어난 시각을 몰라요' 체크 시 시각 칸은 건너뜀
      try { el.focus({ preventScroll: true }); } catch (e) { try { el.focus(); } catch (e2) { } }
      try { var n = el.value.length; el.setSelectionRange(n, n); } catch (e) { }
    }
    function bind(el, len, next, ready, prev) {
      if (!el || el.dataset.pjAdv) return;
      el.dataset.pjAdv = '1';
      el.dataset.prev = el.value || '';
      el.addEventListener('input', function (ev) {
        var raw = el.value, v = String(raw || '').replace(/[^0-9]/g, '').slice(0, len);
        if (v !== raw) el.value = v;
        var before = el.dataset.prev || '';
        var del = ev.inputType ? String(ev.inputType).indexOf('delete') === 0 : v.length < before.length;
        el.dataset.prev = v;
        if (!del && v && (v.length === len || (v.length === 1 && ready && ready(v[0])))) next();
      });
      el.addEventListener('keydown', function (ev) {
        if (ev.isComposing) return;
        if (ev.key === 'Backspace' && prev && (el.value === '' || (el.selectionStart === 0 && el.selectionEnd === 0))) {
          ev.preventDefault();
          prev.focus();
          var t = prev.value.length; try { prev.setSelectionRange(t, t); } catch (e) { }
        }
      });
      el.addEventListener('paste', function (ev) {
        var cb = ev.clipboardData || window.clipboardData;
        var txt = cb && cb.getData ? String(cb.getData('text') || '').trim() : '';
        if (!txt) return;
        var nums = txt.replace(/[^0-9]/g, ''), y = '', mo = '', d = '';
        if (nums.length === 8) { y = nums.slice(0, 4); mo = nums.slice(4, 6); d = nums.slice(6, 8); }
        else if (nums.length === 6) { y = (+nums.slice(0, 2) > 29 ? '19' : '20') + nums.slice(0, 2); mo = nums.slice(2, 4); d = nums.slice(4, 6); }
        else { var mm = txt.match(/^(\d{1,4})\D+(\d{1,2})\D+(\d{1,2})$/); if (mm) { y = mm[1]; mo = pad2(+mm[2]); d = pad2(+mm[3]); } }
        if (y && mo && d) {
          ev.preventDefault();
          yI.value = y; yI.dataset.prev = y; mI.value = mo; mI.dataset.prev = mo; dI.value = d; dI.dataset.prev = d;
          focusNext(tI || $('pjBirthSaveBtn'));
        }
      });
    }
    bind(yI, 4, function () { focusNext(mI); }, null, null);
    bind(mI, 2, function () { focusNext(dI); }, null, yI);
    bind(dI, 2, function () { focusNext(tI || $('pjBirthSaveBtn')); }, function (c) { return c >= '4'; }, mI);
  }

  /* ------------------------------ [#26413] 상단 '팔자결' 로고 → 홈 탭 + 맨 위 ------------------------------
     인기·보관함·마이 화면 헤더의 .pj-wm(브랜드 로고): 클릭/Enter/Space → 열려 있는 시트류를 닫고 홈으로. */
  function bindBrandHome() {
    var wms = document.querySelectorAll('.pj-head .pj-wm');
    for (var i = 0; i < wms.length; i++) {
      (function (w) {
        if (!w || w.dataset.pjHome) return;
        w.dataset.pjHome = '1';
        w.setAttribute('role', 'button');
        w.setAttribute('tabindex', '0');
        w.setAttribute('aria-label', '팔자결 홈으로 이동');
        w.style.cursor = 'pointer';
        function go() {
          try { closeSheet(false); } catch (e) { }
          try { closePrivacySheet(); } catch (e) { }
          try { var m = $('pjUnlinkModal'); if (m && !m.hidden) closeUnlinkModal(); } catch (e) { }
          try { var d = $('pjDraft'); if (d && !d.hidden) d.hidden = true; } catch (e) { }
          setTab('home');
          try { window.scrollTo(0, 0); } catch (e) { }
        }
        w.addEventListener('click', go);
        w.addEventListener('keydown', function (ev) {
          if (ev.key === 'Enter' || ev.key === ' ' || ev.key === 'Spacebar') { ev.preventDefault(); go(); }
        });
      })(wms[i]);
    }
  }

  /* ------------------------------ 이벤트 연결 ------------------------------ */
  function bindEvents() {
    bindBrandHome();
    var bar = $('pjTabbar');
    if (bar) {
      bar.addEventListener('click', function (ev) {
        var a = ev.target && ev.target.closest ? ev.target.closest('a[data-pjtab]') : null;
        if (!a) return;
        ev.preventDefault();
        setTab(a.getAttribute('data-pjtab'));
      });
    }
    // 로그인 바텀시트
    if ($('pjLibLoginBtn')) $('pjLibLoginBtn').addEventListener('click', function () { openSheet('library'); });
    if ($('pjMyLoginBtn')) $('pjMyLoginBtn').addEventListener('click', function () { openSheet('my'); });
    if ($('pjSheetClose')) $('pjSheetClose').addEventListener('click', function () { closeSheet(); });
    if ($('pjSheetSkip')) $('pjSheetSkip').addEventListener('click', function () { closeSheet(); });
    if ($('pjSheetDim')) $('pjSheetDim').addEventListener('click', function () { closeSheet(); });
    if ($('pjSheetKakao')) $('pjSheetKakao').addEventListener('click', function () { startKakaoLogin(); });
    if ($('pjSheetPrivacyBtn')) $('pjSheetPrivacyBtn').addEventListener('click', function () { closeSheet(false); openPrivacySheet(); });
    // 개인정보 보호 방식 시트
    if ($('pjPrivacyClose')) $('pjPrivacyClose').addEventListener('click', closePrivacySheet);
    if ($('pjPrivacyOk')) $('pjPrivacyOk').addEventListener('click', closePrivacySheet);
    if ($('pjPrivacyDim')) $('pjPrivacyDim').addEventListener('click', closePrivacySheet);
    if ($('pjPrivacyGoMy')) $('pjPrivacyGoMy').addEventListener('click', function () {
      closePrivacySheet(); setTab('my');
      var card = $('pjPrivacyCard'); if (card && card.scrollIntoView) { try { card.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) { } }
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Escape') return;
      if ($('pjUnlinkModal') && !$('pjUnlinkModal').hidden) { closeUnlinkModal(); return; }
      if ($('privacySheet') && !$('privacySheet').hidden) { closePrivacySheet(); return; }
      if ($('loginSheet') && !$('loginSheet').hidden) closeSheet();
    });
    // 보관함 필터 칩
    var chips = $('pjLibChips');
    if (chips) chips.addEventListener('click', function (ev) {
      var b = ev.target && ev.target.closest ? ev.target.closest('button[data-pjfilter]') : null;
      if (!b) return;
      state.filter = b.getAttribute('data-pjfilter') || 'all';
      renderLibrary();
    });
    var next = $('pjLibNext');
    if (next) next.addEventListener('click', function () {
      setTab('home');
      var g = $('heroGo2') || $('heroGo'); if (g) { try { g.click(); } catch (e) { } }
    });
    // 주문 연결(claim) 폼
    var form = $('pjClaimForm');
    if (form) {
      form.addEventListener('submit', function (ev) {
        ev.preventDefault();
        var sub = ev.submitter || null;
        var mode = sub ? sub.getAttribute('data-pjclaim') : '';
        if (!mode) {
          var ae = document.activeElement;
          mode = (ae && ae.id === 'pjClaimEmail') ? 'email' : 'code';
        }
        if (mode === 'email') doClaimEmail(); else doClaimCode();
      });
    }
    // 인기 화면
    var pop = $('pjPopularView');
    if (pop) pop.addEventListener('click', function (ev) {
      var t = ev.target && ev.target.closest ? ev.target.closest('[data-pjtopic]') : null;
      if (!t) return;
      var topic = t.getAttribute('data-pjtopic');
      setTab('home');
      try { location.hash = topic; } catch (e) { }
    });
    if ($('pjPopFree')) $('pjPopFree').addEventListener('click', function () {
      setTab('home');
      var g = $('heroGo2') || $('heroGo'); if (g) { try { g.click(); } catch (e) { } }
    });
    // 마이: 출생 정보
    var bf = $('pjBirthForm');
    if (bf) {
      bf.addEventListener('submit', function (ev) { ev.preventDefault(); saveBirthFromMy(); });
      var cal = $('pjBirthCal');
      if (cal) cal.addEventListener('click', function (ev) {
        var b = ev.target && ev.target.closest ? ev.target.closest('button') : null; if (!b) return;
        setSeg(cal, 'data-cal', b.getAttribute('data-cal'));
        var lr = $('pjBirthLeapRow'); if (lr) lr.hidden = b.getAttribute('data-cal') !== 'lunar';
      });
      var gen = $('pjBirthGender');
      if (gen) gen.addEventListener('click', function (ev) {
        var b = ev.target && ev.target.closest ? ev.target.closest('button') : null; if (!b) return;
        setSeg(gen, 'data-sex', b.getAttribute('data-sex'));
      });
      var up = $('pjBirthUnknown');
      if (up) up.addEventListener('change', function () { var t = $('pjBirthTime'); if (t) { t.disabled = up.checked; if (up.checked) t.value = ''; } });
      bindBirthAutoAdvance();   // [#26382] 년→월→일→태어난 시각 자동 넘김(홈 무료 풀이 폼과 같은 동작)
      bindBirthTimeAuto();      // [#26394] 1350 → 오후 1:50 (홈 무료 풀이 폼과 같은 시각 표기)
    }
    if ($('pjBirthDelBtn')) $('pjBirthDelBtn').addEventListener('click', deleteBirthFromMy);
    if ($('pjLogoutBtn')) $('pjLogoutBtn').addEventListener('click', doLogout);
    if ($('pjUnlinkBtn')) $('pjUnlinkBtn').addEventListener('click', openUnlinkModal);
    if ($('pjUnlinkCancel')) $('pjUnlinkCancel').addEventListener('click', closeUnlinkModal);
    if ($('pjUnlinkDim')) $('pjUnlinkDim').addEventListener('click', closeUnlinkModal);
    if ($('pjUnlinkConfirm')) $('pjUnlinkConfirm').addEventListener('click', doUnlink);
    // 첫 무료 풀이 제출 → (체크돼 있으면) 출생 정보 계정 저장
    document.addEventListener('click', function (ev) {
      var cta = ev.target && ev.target.closest ? ev.target.closest('.gcta[data-go]') : null;
      if (cta) maybeSaveProfileOnSubmit();
      // 신년 오버레이 제출 → 저장돼 있으면 자동 입력 유지
      var nyGo = ev.target && ev.target.closest ? ev.target.closest('#nyGo') : null;
      if (nyGo && state.me && state.birth) fillNyForm(state.birth);
      // 주제 버튼 → 페이지가 Rst() 로 이름·성별만 지우므로 60ms 뒤 다시 채운다
      var topicBtn = ev.target && ev.target.closest ? ev.target.closest('#xtp button') : null;
      if (topicBtn) setTimeout(refillAfterTopic, 60);
    }, true);
  }

  /* ------------------------------ 화면 변화 감시(자동 입력·체크박스 재삽입) ------------------------------ */
  function observeDom() {
    var deb = 0;
    try { var lkEl = $('lock'); if (lkEl) new MutationObserver(function () { footPlace(); }).observe(lkEl, { childList: true }); } catch (e) { }
    function kick() {
      clearTimeout(deb);
      deb = setTimeout(function () {
        ensureSaveProfileCheckbox();
        ensureResultFoot();
        if (state.me && state.birth) applyBirthPrefill();
      }, 40);
    }
    try {
      var mo = new MutationObserver(kick);
      var step = $('step'); if (step) mo.observe(step, { childList: true, subtree: true });
      var ovBody = $('ovBody'); if (ovBody) mo.observe(ovBody, { childList: true, subtree: true });
    } catch (e) { }
    // 결제 막대(#paydock) 첫 등장 → '결제 전' 로그인 시트(7일 1회 · 비로그인만)
    try {
      var pd = $('paydock');
      if (pd) {
        var po = new MutationObserver(function () {
          /* 2026-12-26 night P0: 결제 막대 첫 등장 시 로그인 시트 자동 오픈 OFF
             — 결제는 로그인 없이 되므로 손님이 '보관함에 담기'·로그인 버튼을 직접 누를 때만 연다 */
          if (pd.classList.contains('on') && !state.me && !state.paySheetShown) {
            state.paySheetShown = true;
          }
        });
        po.observe(pd, { attributes: true, attributeFilter: ['class'] });
      }
    } catch (e) { }
  }

  /* ------------------------------ 시작 ------------------------------ */
  function renderWho() {
    ['pjLibWho', 'pjMyWho', 'pjPopWho'].forEach(function (id) {
      var w = $(id);
      if (!w) return;
      w.textContent = '';
      if (state.me) {
        // [#25791] 회원번호·닉네임만 받는다 — 상단 칩에는 닉네임만 표시(프로필 사진 없음)
        w.appendChild(document.createTextNode((state.me.nickname || '회원') + '님'));
      } else {
        w.textContent = '로그인 전';
      }
    });
  }

  function boot() {
    document.body.classList.add('has-tabbar');
    cleanupLoginQuery();
    bindEvents();
    observeDom();

    // #library 같은 예전 해시 → ?tab=library 로 정리
    var h = (location.hash || '').replace(/^#/, '').toLowerCase();
    if (TAB_KEYS.indexOf(h) >= 0) {
      try { history.replaceState(history.state || null, '', tabUrl(h)); } catch (e) { }
    }
    state.tab = tabFromUrl();
    showView(state.tab);

    refreshMe().then(function (me) {
      renderWho();
      if (!me) {
        handleLoginPending();   /* 2026-12-26 night P0: 로그인 취소·뒤로 가기 복귀도 보던 결과를 바로 복원 */
        ensureSaveProfileCheckbox(); renderMy(); renderLibrary(); return;
      }
      return handleLoginPending()
        .then(function () { return refreshBirth(); })
        .then(function () { return autoClaimGuest(); })
        .then(function () { return loadLibrary(); })
        .then(function () {
          renderWho(); renderMy(); renderLibrary();
          ensureSaveProfileCheckbox();
          ensureResultFoot();
          applyBirthPrefill();
        });
    }).catch(function () {
      renderWho(); renderMy(); renderLibrary(); ensureSaveProfileCheckbox();
    });

    // 자동 입력: 폼이 비어 있고 저장된 출생 정보가 있으면 첫 진입에도 한 번 더
    setTimeout(function () { if (state.me && state.birth) applyBirthPrefill(); }, 300);
    setTimeout(function () { if (state.me && state.birth) applyBirthPrefill(); }, 1200);
  }

  // 테스트·검증용 최소 훅(개인정보 없음)
  window.__pjMongsilHooks = {
    state: state,
    refresh: function () { return refreshMe().then(function () { return refreshBirth(); }).then(loadLibrary); },
    applyBirthPrefill: applyBirthPrefill
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
