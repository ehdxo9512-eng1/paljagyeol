/* 2027-01-01 — 결제·열람 후 리뷰 작성 팝업 (형준님 #50619 승인)
   시안: work/paljagyeol/review-popup-2027-01-01/mock/report_review_mock.html
   - 서버 템플릿(_rv_popup.html)은 유료(amount>0)·결제완료·후기 미작성 주문에만 #rvf / #rvSheet 를 렌더한다.
   - 등록: 기존 POST /api/reviews 그대로 {orderId(=order_token), rating, body, nickname, consent:true, website} 를 보낸다.
   - 자동 팝업: 리포트 끝(.rvf 35% 이상 보임) + 2.5초 → 주문당 1회만(data-auto='0' 이면 자동 없음 · 상시 버튼만).
     localStorage 키는 'pj_rv_popup_v1:' + sha256(order_token)[:16] — 토큰 원문은 저장하지 않는다.
   - 상시 「후기 작성하기」 버튼은 기록과 무관하게 항상 열린다. */
(function () {
  'use strict';

  var sheet = document.getElementById('rvSheet');
  var rvf = document.getElementById('rvf');
  if (!sheet || !rvf || !document.getElementById('rvForm')) return;

  var form = document.getElementById('rvForm'), done = document.getElementById('rvDone');
  var stars = Array.prototype.slice.call(document.getElementById('rvStars').querySelectorAll('.rv-star'));
  var fText = document.getElementById('rvText'), fNick = document.getElementById('rvNick');
  var fConsent = document.getElementById('rvConsent'), fHp = document.getElementById('rvHp');
  var fOrder = document.getElementById('rvOrderId');
  var submitBtn = document.getElementById('rvSubmit');
  var panel = sheet.querySelector('.rv-panel');
  var RATE_WORD = ['', '아쉬워요', '그저 그래요', '괜찮아요', '좋아요', '아주 좋아요'];

  var AUTO = sheet.getAttribute('data-auto') !== '0';   // screen.html(990원 업셀 화면)은 false → 상시 버튼만
  var AUTO_DELAY = 2500;                                  // 2027-01-01 01:31 합의: 끝 도달 2~3초 뒤
  var ORDER_HASH = (sheet.getAttribute('data-hash') || '').replace(/[^a-f0-9]/g, '');
  var SEEN_KEY = ORDER_HASH.length >= 8 ? ('pj_rv_popup_v1:' + ORDER_HASH) : '';
  var state = { rating: 0, submitting: false, lastFocus: null };

  /* ---------- 열기 / 닫기 ---------- */
  function openSheet() {
    state.lastFocus = document.activeElement;
    form.hidden = false;
    done.hidden = true;
    clearErrors();
    updateTone();
    sheet.hidden = false;
    document.body.classList.add('rv-lock');
    try { panel.focus({ preventScroll: true }); } catch (e) {}
  }
  function closeSheet() {
    if (sheet.hidden) return;
    sheet.hidden = true;
    document.body.classList.remove('rv-lock');
    try { if (state.lastFocus && state.lastFocus.focus) state.lastFocus.focus({ preventScroll: true }); } catch (e) {}
  }
  function closeLater() {             // × · 다음에 할게요 · 바깥(어두운 곳) 탭 · Esc
    markSeen();
    closeSheet();
  }
  function markSeen() { if (SEEN_KEY) { try { localStorage.setItem(SEEN_KEY, '1'); } catch (e) {} } }
  function isSeen() { if (!SEEN_KEY) return false; try { return localStorage.getItem(SEEN_KEY) === '1'; } catch (e) { return false; } }
  function hideRvf() { rvf.hidden = true; }

  document.getElementById('rvOpenBtn').addEventListener('click', openSheet);
  document.getElementById('rvX').addEventListener('click', closeLater);
  document.getElementById('rvLater').addEventListener('click', closeLater);
  document.getElementById('rvDim').addEventListener('click', closeLater);
  document.getElementById('rvDoneClose').addEventListener('click', closeLater);
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !sheet.hidden) closeLater(); });

  /* ---------- 별점 (기본 선택 없음 · 1~5 모두 그대로) ---------- */
  function setRating(n) {
    state.rating = n;
    stars.forEach(function (b, i) {
      var on = (i + 1) <= n;
      b.classList.toggle('on', on);
      b.setAttribute('aria-checked', (i + 1) === n ? 'true' : 'false');
      b.tabIndex = ((i + 1) === n || (n === 0 && i === 0)) ? 0 : -1;
    });
    document.getElementById('rvRateTxt').textContent = n ? (n + '점 · ' + RATE_WORD[n]) : '눌러서 골라 주세요';
    hideError('rating');
    updateTone();
  }
  document.getElementById('rvStars').addEventListener('click', function (ev) {
    var b = ev.target.closest ? ev.target.closest('.rv-star') : null;
    if (!b) return;
    setRating(parseInt(b.getAttribute('data-score'), 10) || 0);
  });
  document.getElementById('rvStars').addEventListener('keydown', function (ev) {
    if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
    ev.preventDefault();
    var cur = state.rating || 1;
    var nxt = ev.key === 'ArrowRight' ? Math.min(5, cur + 1) : Math.max(1, cur - 1);
    setRating(nxt);
    if (stars[nxt - 1]) stars[nxt - 1].focus();
  });

  /* ---------- 입력 ---------- */
  function updateLen() { document.getElementById('rvLen').textContent = fText.value.length + ' / 300'; }
  fText.addEventListener('input', function () { updateLen(); hideError('text'); updateTone(); });
  fNick.addEventListener('input', function () { updateTone(); });
  fConsent.addEventListener('change', function () { if (fConsent.checked) hideError('consent'); updateTone(); });

  function isFormReady() {
    var text = fText.value.trim();
    return state.rating >= 1 && text.length >= 10 && text.length <= 300 && fConsent.checked === true;
  }
  function updateTone() {
    if (state.submitting) return;
    var ready = isFormReady();
    submitBtn.classList.toggle('is-off', !ready);
    submitBtn.setAttribute('data-ready', ready ? '1' : '0');
  }

  /* ---------- 오류 표시 ---------- */
  var ERR = {
    rating: document.getElementById('rvErrRating'),
    text: document.getElementById('rvErrText'),
    consent: document.getElementById('rvErrConsent'),
    general: document.getElementById('rvErrGeneral')
  };
  function hideError(k) { if (ERR[k]) { ERR[k].hidden = true; ERR[k].textContent = ''; } }
  function showError(k, msg) { if (ERR[k]) { ERR[k].textContent = msg; ERR[k].hidden = false; } }
  function clearErrors() {
    hideError('rating'); hideError('text'); hideError('consent'); hideError('general');
    fText.removeAttribute('aria-invalid'); fConsent.removeAttribute('aria-invalid');
  }
  function validate() {
    var errs = {};
    if (!state.rating) errs.rating = '별점을 1~5점 중에 골라 주세요. (기본으로 골라 둔 점수는 없어요)';
    var text = fText.value.trim();
    if (text.length < 10) errs.text = '후기를 10자 이상 적어 주세요.';
    else if (text.length > 300) errs.text = '후기는 300자까지 적을 수 있어요.';
    if (!fConsent.checked) errs.consent = '후기 공개에 동의해 주세요.';
    return errs;
  }

  function setSubmitting(on) {
    state.submitting = on;
    submitBtn.disabled = on;
    submitBtn.textContent = on ? '등록 중…' : '등록하기';
    updateTone();
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (state.submitting) return;
    clearErrors();
    var errs = validate();
    var keys = Object.keys(errs);
    if (keys.length) {
      keys.forEach(function (k) { showError(k, errs[k]); });
      if (errs.rating) { try { stars[0].focus(); } catch (e) {} }
      else if (errs.text) { fText.setAttribute('aria-invalid', 'true'); fText.focus(); }
      else if (errs.consent) { fConsent.setAttribute('aria-invalid', 'true'); fConsent.focus(); }
      return;
    }
    setSubmitting(true);
    var payload = {
      orderId: String(fOrder ? fOrder.value : '').trim(),
      rating: state.rating,
      body: fText.value.trim(),
      nickname: fNick.value.trim(),
      consent: true,
      website: fHp ? String(fHp.value || '') : ''
    };
    fetch('/api/reviews', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return { status: r.status, j: j || {} }; });
    }).then(function (res) {
      var j = res.j || {};
      if (res.status === 201 && j.ok) {
        hideRvf();
        markSeen();
        setSubmitting(false);
        showDone(j.message || '후기가 게시됐어요.', j.status || 'published');
        return;
      }
      setSubmitting(false);
      var err = j.error || {};
      var code = err.code || '';
      var msg = err.message || '후기를 등록하지 못했어요. 잠시 후 다시 시도해 주세요.';
      if (res.status === 409 || code === 'REVIEW_ALREADY_SUBMITTED') {
        hideRvf();
        markSeen();
        showDone(err.message || '이미 이 주문으로 남긴 후기가 있어요.', 'already');
        return;
      }
      var f = err.field || '';
      if (f === 'rating' || code === 'REVIEW_RATING_INVALID') {
        showError('rating', msg);
        try { stars[0].focus(); } catch (e) {}
      } else if (f === 'body' || code === 'REVIEW_BODY_LENGTH') {
        showError('text', msg); fText.setAttribute('aria-invalid', 'true');
      } else if (f === 'consent' || code === 'REVIEW_CONSENT_REQUIRED') {
        showError('consent', msg); fConsent.setAttribute('aria-invalid', 'true');
      } else {
        showError('general', msg);
      }
    }).catch(function () {
      setSubmitting(false);
      showError('general', '요청에 실패했어요. 잠시 후 다시 시도해 주세요.');
    });
  });

  function showDone(msg, status) {
    form.hidden = true;
    done.hidden = false;
    document.getElementById('rvDoneT').textContent = msg || '후기가 게시됐어요.';
    var sub = document.getElementById('rvDoneS');
    if (sub) {
      sub.hidden = (status === 'already');
      sub.textContent = (status === 'pending')
        ? '확인이 끝나면 팔자결 후기에 보여요.'
        : '작성한 후기는 팔자결 후기 섹션에 보여요.';
    }
    try { document.getElementById('rvDoneClose').focus({ preventScroll: true }); } catch (e) {}
  }

  /* ---------- 주문당 자동 팝업 1회: 리포트 끝부분(.rvf 35% 이상 보임) + 0.5초 ---------- */
  var autoArmed = true;
  function autoOpenOnce() {
    if (!autoArmed) return;
    autoArmed = false;
    if (isSeen()) return;
    if (!sheet.hidden) return;
    markSeen();
    openSheet();
  }
  if (AUTO && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          io.disconnect();
          setTimeout(autoOpenOnce, AUTO_DELAY);
        }
      });
    }, { threshold: 0.35 });
    io.observe(rvf);
  }

  updateLen();
  updateTone();
})();
