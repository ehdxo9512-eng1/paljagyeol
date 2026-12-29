/* ==========================================================================
   팔자결 실제 후기 — reviews_section.js (v1.2 · 2026-12-29 22:31 클로드·뮤즈 검수 반영)
   - GET  {API}/api/reviews?page=N&size=3  → 공개 후기만(서버 is_visible=1) 렌더
   - POST {API}/api/reviews               → 후기 작성 (#rvSheet 바텀시트)
   - 모든 값은 textContent 로만 넣습니다(innerHTML 에 손님 글을 넣지 않음).
   - API 주소: window.PJ_API_BASE → 있으면 그것, 운영 도메인이면 api.paljagyeol.com,
     아니면 같은 출처. (mongsil_library.js 와 같은 규칙)
   - 20:06 검수: 일주 배지·띠 아바타 제거(단색 별 ✦) · 평균 별점은 total>=5 일 때만 ·
     페이지 버튼은 pages>1 일 때만 · 1건 이상도 상·하단 [후기 작성하기] ·
     후기 등록하기 버튼 비활성 톤(눌러도 인라인 오류 안내) · 공개 동의 터치 영역 44px+
   - 2026-12-29 22:31 검수: 완료 문구는 서버 응답(message)을 그대로 쓴다 — 보류(pending)는
     「후기를 잘 받았어요…」, 위기·폭력은 도움 전화 안내. 「게시됐어요」는 published 일 때만.
   ========================================================================== */
(function () {
  'use strict';
  var sec = document.getElementById('reviews');
  if (!sec || sec.getAttribute('data-rv-ready') === '1') return;
  sec.setAttribute('data-rv-ready', '1');

  var PROD_HOST = /(^|\.)paljagyeol\.com$/i.test(location.hostname);
  var API = (typeof window.PJ_API_BASE === 'string')
    ? window.PJ_API_BASE.replace(/\/+$/, '')
    : (PROD_HOST ? 'https://api.paljagyeol.com' : location.origin);
  var SIZE = parseInt(sec.getAttribute('data-size') || '3', 10) || 3;
  var TOPIC_FALLBACK = { newyear: '2027 신년', love: '연애·결혼', wealth: '재물·돈길', relation: '인연', work: '일·이직', today: '오늘 하루 내 결', other: '팔자결' };
  var AVG_MIN_COUNT = 5;   // 평균 별점은 공개 후기가 5개 이상일 때만 표시(20:06 검수)
  var AVI = '✦';         // 단색 별 아이콘 아바타(띠 아바타 제거)
  var MSG_PUBLISHED = '후기가 게시됐어요.';
  var MSG_HOLD = '후기를 잘 받았어요. 연락처나 주소(링크)처럼 확인이 필요한 말이 있어 살펴본 뒤 올려 드릴게요.';

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  var state = { page: 1, pages: 1, total: 0, average: 0, rating: 0, submitting: false, lastFocus: null, loaded: false };

  var sSummary = $('rvSummary'), sAvg = $('rvAvg'), sCount = $('rvCount'), sSumOnly = $('rvSumOnly'), sSumOnlyN = $('rvSumOnlyN');
  var sHas = $('rvHas'), sPager = $('rvPager'), sPrev = $('rvPrev'), sNext = $('rvNext'), sPgno = $('rvPgno');
  var sList = $('rvList'), sEmpty = $('rvEmpty');
  var sheet = $('rvSheet'), form = $('rvForm'), done = $('rvDone');
  var pol = $('rvPolicy'), polBtn = $('rvPolicyBtn'), polClose = $('rvPolicyClose'), polX = $('rvPolicyX'), polDim = $('rvPolicyDim');

  /* ------------------------------ 목록 ------------------------------ */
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

  function load(page) {
    page = Math.max(1, page || 1);
    return fetchJSON('/api/reviews?page=' + page + '&size=' + SIZE).then(function (res) {
      if (!res.ok || !res.body || res.body.ok !== true) throw new Error('bad response');
      state.loaded = true;
      apply(res.body);
      return res.body;
    }).catch(function () {
      // API 가 없거나 실패하면 깨진 빈칸을 보여 주지 않는다(섹션 숨김 유지).
      if (!state.loaded) sec.hidden = true;
    });
  }

  function apply(data) {
    var total = Math.max(0, parseInt(data.total || 0, 10) || 0);
    state.total = total;
    state.page = parseInt(data.page || 1, 10) || 1;
    state.pages = parseInt(data.pages || 1, 10) || 1;
    state.average = Number(data.average || 0) || 0;
    state.reviews = Array.isArray(data.reviews) ? data.reviews : [];

    sec.hidden = false;

    if (total > 0) {
      var showAvg = total >= AVG_MIN_COUNT;
      sSummary.hidden = !showAvg;
      if (sSumOnly) sSumOnly.hidden = showAvg;
      if (showAvg) {
        sAvg.textContent = state.average.toFixed(1);
        sCount.textContent = '(' + total + '개)';
      } else if (sSumOnlyN) {
        sSumOnlyN.textContent = String(total);
      }
      sEmpty.hidden = true;
      sHas.hidden = false;
      // 페이지 버튼은 2쪽 이상일 때만
      if (sPager) sPager.hidden = state.pages <= 1;
      sPgno.textContent = state.page + ' / ' + state.pages;
      sPrev.disabled = state.page <= 1;
      sNext.disabled = state.page >= state.pages;
      renderList();
    } else {
      sSummary.hidden = true;
      if (sSumOnly) sSumOnly.hidden = true;
      sHas.hidden = true;
      sEmpty.hidden = false;
    }
  }

  function renderList() {
    sList.textContent = '';
    state.reviews.forEach(function (r) {
      sList.appendChild(buildCard(r));
    });
  }

  function buildCard(r) {
    var li = el('li', 'rv-card');
    var head = el('div', 'rv-head');

    // visual-tone-v1: 먹색 원 + 금박 이니셜 (닉네임 첫 글자 · 회색 ✦ 플레이스홀더 제거)
    var ava = el('span', 'rv-ava', (String(r.nickname || '').trim().charAt(0) || '結'));
    ava.setAttribute('aria-hidden', 'true');

    var who = el('div', 'rv-who');
    var name = el('p', 'rv-name', (r.nickname || '익명') + ' 님');
    who.appendChild(name);

    // 주제 태그만 — 일주 배지는 20:06 검수로 제거
    var chips = el('div', 'rv-chips');
    var topicLabel = r.topicLabel || TOPIC_FALLBACK[r.topic] || '';
    if (topicLabel && r.topic !== 'baby') chips.appendChild(el('span', 'rv-chip topic', topicLabel));  // 예: 2027 신년
    if (chips.childNodes.length) who.appendChild(chips);

    // visual-tone-v1: 날짜·별점은 하단 메타 행으로 분리 (값 자체는 그대로)
    var score = el('span', 'rv-score');
    score.setAttribute('role', 'img');
    var rating = Number(r.rating || 0);
    score.setAttribute('aria-label', '별점 ' + rating.toFixed(1) + '점');
    score.appendChild(el('i', 'rv-st', '★'));
    score.appendChild(document.createTextNode(rating.toFixed(1)));

    head.appendChild(ava);
    head.appendChild(who);
    li.appendChild(head);
    li.appendChild(el('p', 'rv-text', r.body || ''));
    var meta = el('div', 'rv-meta');
    meta.appendChild(el('span', 'rv-date', r.date || ''));
    meta.appendChild(score);
    li.appendChild(meta);
    return li;
  }

  sPrev.addEventListener('click', function () {
    if (state.page > 1) gotoPage(state.page - 1);
  });
  sNext.addEventListener('click', function () {
    if (state.page < state.pages) gotoPage(state.page + 1);
  });
  function gotoPage(p) {
    load(p).then(function () {
      var y = sec.getBoundingClientRect().top + (window.pageYOffset || document.documentElement.scrollTop || 0) - 10;
      try { window.scrollTo({ top: Math.max(0, y), behavior: 'smooth' }); } catch (e) { window.scrollTo(0, Math.max(0, y)); }
    });
  }

  /* ------------------------------ 작성 시트 ------------------------------ */
  var fCode = $('rvCode'), fNick = $('rvNick'), fText = $('rvText'), fConsent = $('rvConsent'), fHp = $('rvHp');
  var eCode = $('rvErrCode'), eRating = $('rvErrRating'), eBody = $('rvErrBody'), eConsent = $('rvErrConsent'), eForm = $('rvErrForm');
  var stars = $('rvStars') ? Array.prototype.slice.call($('rvStars').querySelectorAll('.rv-star')) : [];
  var submitBtn = $('rvSubmit');

  function openSheet(prefill) {
    state.lastFocus = document.activeElement;
    form.hidden = false;
    done.hidden = true;
    clearErrors();
    if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = '후기 등록하기'; }
    updateTone();
    if (prefill) fCode.value = String(prefill).toUpperCase();
    updateTone();
    sheet.hidden = false;
    document.body.classList.add('rv-lock');
    try {
      var first = fCode.value ? (stars[0] || fNick) : fCode;
      if (first) first.focus({ preventScroll: true });
    } catch (e) { }
  }

  function closeSheet() {
    if (sheet.hidden) return;
    sheet.hidden = true;
    document.body.classList.remove('rv-lock');
    try { if (state.lastFocus && state.lastFocus.focus) state.lastFocus.focus({ preventScroll: true }); } catch (e) { }
  }

  $('rvWriteBtn').addEventListener('click', function () { openSheet(''); });
  if ($('rvWriteBtnTop')) $('rvWriteBtnTop').addEventListener('click', function () { openSheet(''); });
  if ($('rvWriteBtnBottom')) $('rvWriteBtnBottom').addEventListener('click', function () { openSheet(''); });
  $('rvClose').addEventListener('click', closeSheet);
  $('rvDim').addEventListener('click', closeSheet);
  $('rvDoneClose').addEventListener('click', closeSheet);

  /* ------------------------------ 운영정책 모달 (2026-12-29) ------------------------------ */
  var policyLast = null;
  function openPolicy() {
    if (!pol) return;
    policyLast = document.activeElement;
    pol.hidden = false;
    document.body.classList.add('rv-lock');
    try { (polClose || polX).focus({ preventScroll: true }); } catch (e) { }
  }
  function closePolicy() {
    if (!pol || pol.hidden) return;
    pol.hidden = true;
    if (sheet.hidden) document.body.classList.remove('rv-lock');
    try { if (policyLast && policyLast.focus) policyLast.focus({ preventScroll: true }); } catch (e) { }
  }
  if (polBtn) polBtn.addEventListener('click', openPolicy);
  if (polClose) polClose.addEventListener('click', closePolicy);
  if (polX) polX.addEventListener('click', closePolicy);
  if (polDim) polDim.addEventListener('click', closePolicy);

  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    if (pol && !pol.hidden) { closePolicy(); return; }
    if (!sheet.hidden) closeSheet();
  });

  // 별점
  function setRating(n) {
    state.rating = n;
    stars.forEach(function (b, i) {
      var on = (i + 1) <= n;
      b.classList.toggle('on', on);
      b.setAttribute('aria-checked', (i + 1) === n ? 'true' : 'false');
      b.tabIndex = (i + 1) === n || (n === 0 && i === 0) ? 0 : -1;
    });
    hideError('rating');
    updateTone();
  }
  if ($('rvStars')) {
    $('rvStars').addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('.rv-star') : null;
      if (!b) return;
      setRating(parseInt(b.getAttribute('data-score'), 10) || 0);
    });
    $('rvStars').addEventListener('keydown', function (ev) {
      if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
      ev.preventDefault();
      var cur = state.rating || 1;
      var nxt = ev.key === 'ArrowRight' ? Math.min(5, cur + 1) : Math.max(1, cur - 1);
      setRating(nxt);
      var b = stars[nxt - 1];
      if (b) b.focus();
    });
  }

  // 글자 수
  function updateLen() {
    var n = fText.value.length;
    var lenEl = $('rvLen');
    if (lenEl) lenEl.textContent = n + ' / 300';
  }
  fText.addEventListener('input', function () { updateLen(); hideError('body'); updateTone(); });
  fCode.addEventListener('input', function () { fCode.value = fCode.value.toUpperCase().replace(/[^A-Z0-9]/g, ''); hideError('code'); updateTone(); });
  fConsent.addEventListener('change', function () { if (fConsent.checked) hideError('consent'); updateTone(); });

  // 조건 충족 여부 — 버튼은 시각적 비활성 톤만 바꾸고, 누르면 부족한 칸 오류를 인라인으로 보여 준다
  function isFormReady() {
    var code = fCode.value.trim().toUpperCase();
    var text = fText.value.trim();
    return /^[A-Z0-9]{8,}$/.test(code) && state.rating >= 1 && text.length >= 10 && text.length <= 300 && fConsent.checked === true;
  }
  function updateTone() {
    if (!submitBtn || state.submitting) return;
    var ready = isFormReady();
    submitBtn.classList.toggle('is-off', !ready);
    submitBtn.setAttribute('data-ready', ready ? '1' : '0');
  }

  // 오류 표시
  var ERR_EL = { code: eCode, rating: eRating, body: eBody, consent: eConsent };
  var ERR_IN = { code: fCode, rating: $('rvStars'), body: fText, consent: fConsent };
  function hideError(field) {
    var e = ERR_EL[field]; if (e) { e.hidden = true; e.textContent = ''; }
    var i = ERR_IN[field]; if (i) { i.removeAttribute('aria-invalid'); }
    if (eForm) { eForm.hidden = true; eForm.textContent = ''; }
  }
  function showError(field, msg) {
    var e = ERR_EL[field];
    if (e) { e.textContent = msg; e.hidden = false; }
    var i = ERR_IN[field]; if (i) i.setAttribute('aria-invalid', 'true');
  }
  function clearErrors() {
    Object.keys(ERR_EL).forEach(hideError);
    if (eForm) { eForm.hidden = true; eForm.textContent = ''; }
  }
  function validate() {
    var errs = {};
    var code = fCode.value.trim().toUpperCase();
    if (!code) errs.code = '결제하신 풀이 번호 8자리를 넣어 주세요.';
    else if (!/^[A-Z0-9]{8,}$/.test(code)) errs.code = '풀이 번호는 영문·숫자 8자리예요. (예: ABCD2345)';
    if (!state.rating) errs.rating = '별점을 골라 주세요.';
    var text = fText.value.trim();
    if (text.length < 10) errs.body = '후기를 10자 이상 적어 주세요.';
    else if (text.length > 300) errs.body = '후기는 300자까지 적을 수 있어요.';
    if (!fConsent.checked) errs.consent = '후기 공개에 동의해 주세요.';
    return errs;
  }
  function fieldOfServer(field, code) {
    if (field === 'orderCode' || field === 'code' || field === 'orderId') return 'code';
    if (field === 'rating' || field === 'body' || field === 'consent') return field;
    if (code === 'REVIEW_ORDER_REQUIRED' || code === 'REVIEW_ORDER_NOT_FOUND' || code === 'REVIEW_ORDER_NOT_PAID' || code === 'REVIEW_ALREADY_SUBMITTED') return 'code';
    if (code === 'REVIEW_RATING_INVALID') return 'rating';
    if (code === 'REVIEW_BODY_LENGTH' || code === 'REVIEW_BLOCKED') return 'body';
    if (code === 'REVIEW_CONSENT_REQUIRED') return 'consent';
    return '';
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (state.submitting) return;
    clearErrors();
    var errs = validate();
    var keys = Object.keys(errs);
    if (keys.length) {
      keys.forEach(function (k) { showError(k, errs[k]); });
      var first = keys[0];
      try {
        if (first === 'rating') { (stars[0] || fCode).focus(); }
        else if (ERR_IN[first]) ERR_IN[first].focus();
      } catch (e) { }
      return;
    }
    state.submitting = true;
    submitBtn.disabled = true;
    submitBtn.textContent = '등록 중…';
    fetchJSON('/api/reviews', {
      method: 'POST',
      body: {
        orderCode: fCode.value.trim().toUpperCase(),
        nickname: fNick.value.trim(),
        rating: state.rating,
        body: fText.value.trim(),
        consent: fConsent.checked === true,
        website: fHp.value
      }
    }).then(function (res) {
      state.submitting = false;
      submitBtn.disabled = false;
      submitBtn.textContent = '후기 등록하기';
      if (res.ok && res.body && res.body.ok === true) {
        // 2026-12-29 22:31 검수 ② — 보류(pending)일 때 「게시됐어요」로 떨어지지 않는다.
        // 서버가 보내는 문구(공통 보류 / 위기 HELP / 폭력 HARM)를 그대로 보여 준다.
        var doneMsg = res.body.message || (res.body.status === 'pending' ? MSG_HOLD : MSG_PUBLISHED);
        showDone(doneMsg);
        resetForm();
        load(state.page);
        return;
      }
      updateTone();
      var err = (res.body && res.body.error) || {};
      var field = fieldOfServer(err.field, err.code);
      var msg = err.message || '후기를 등록하지 못했어요. 잠시 뒤 다시 시도해 주세요.';
      if (field) {
        showError(field, msg);
        try { if (field === 'rating') (stars[0] || fCode).focus(); else ERR_IN[field].focus(); } catch (e) { }
      } else {
        eForm.textContent = msg;
        eForm.hidden = false;
      }
    }).catch(function () {
      state.submitting = false;
      submitBtn.disabled = false;
      submitBtn.textContent = '후기 등록하기';
      updateTone();
      eForm.textContent = '연결이 잠시 끊겼어요. 다시 한 번 눌러 주세요.';
      eForm.hidden = false;
    });
  });

  function resetForm() {
    try { form.reset(); } catch (e) { }
    state.rating = 0;
    stars.forEach(function (b) { b.classList.remove('on'); b.setAttribute('aria-checked', 'false'); b.tabIndex = -1; });
    if (stars[0]) stars[0].tabIndex = 0;
    updateLen();
    updateTone();
  }

  function showDone(msg) {
    form.hidden = true;
    done.hidden = false;
    $('rvDoneT').textContent = msg;
    try { $('rvDoneClose').focus({ preventScroll: true }); } catch (e) { }
  }

  /* ------------------------------ 시작 ------------------------------ */
  var params = new URLSearchParams(location.search);
  var autoOpen = params.get('review') === '1' || params.get('rv') === '1';
  var prefill = params.get('code') || params.get('order') || '';

  load(1).then(function () {
    if (autoOpen) openSheet(prefill);
    else if (location.hash === '#reviews') {
      try { sec.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) { }
    }
  });

  // 시험·검증용 훅
  updateTone();
  window.__pjReviewsHooks = {
    state: state,
    reload: function () { return load(state.page); },
    open: openSheet,
    close: closeSheet,
    openPolicy: openPolicy,
    closePolicy: closePolicy,
    api: API
  };
})();
