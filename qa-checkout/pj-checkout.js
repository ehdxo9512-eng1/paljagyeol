/*!
 * 팔자결 체크아웃 클라이언트 (pages-repo/index.html 연동용 참고 구현)
 *
 * <script src="https://api.paljagyeol.com/static/pj-checkout.js"></script>
 * window.PJCheckout.start({ productId: 'topic_19800' })
 *
 * - 서버: work/paljagyeol/checkout-server (POST /api/orders, /api/payments/complete)
 * - 노출 결제수단은 서버 /api/config 의 card·kakaopay·tosspay 3개만 쓴다.
 * - 같은 입력이면 sessionStorage 의 idempotencyKey 를 재사용해 중복 주문을 막는다.
 */
(function () {
  var API_BASE = (window.PJ_API_BASE || window.location.origin).replace(/\/$/, '');
  if (window.location.protocol === 'file:' || /paljagyeol\.com$/.test(location.hostname)) {
    // 로컬 파일/정적 사이트에서 열었을 때는 별도로 지정하지 않으면 api 서브도메인
    if (!window.PJ_API_BASE) API_BASE = 'https://api.paljagyeol.com';
  }
  var cfgCache = null;

  function getConfig() {
    if (cfgCache) return Promise.resolve(cfgCache);
    return fetch(API_BASE + '/api/config', { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (c) { cfgCache = c; return c; });
  }

  function uid() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    return 'idem-' + Date.now() + '-' + Math.random().toString(16).slice(2);
  }

  function idemKey(payload) {
    var hash = JSON.stringify(payload);
    var st = {};
    try { st = JSON.parse(sessionStorage.getItem('pj_idem') || '{}'); } catch (e) {}
    if (st.hash !== hash || !st.key) {
      st = { hash: hash, key: uid() };
      sessionStorage.setItem('pj_idem', JSON.stringify(st));
    }
    return st.key;
  }

  function text(id) { var e = document.getElementById(id); return e ? String(e.value || '').trim() : ''; }
  function checked(id) { var e = document.getElementById(id); return !!(e && e.checked); }
  function selectedText(id) {
    var e = document.getElementById(id);
    return (e && e.selectedOptions && e.selectedOptions[0]) ? e.selectedOptions[0].textContent.trim() : '';
  }

  function collectFromPage() {
    var cal = document.querySelector('#nyCal [aria-pressed="true"]');
    var timeEl = document.getElementById('nyT');
    var unknown = checked('nyU') || (!timeEl && checked('unk'));
    var time = unknown ? null : ((timeEl && timeEl.value) || text('tt') || null);
    var birth = {
      calendar: (cal && cal.dataset && cal.dataset.v === 'lun') ? 'lunar' : (checked('lun') ? 'lunar' : 'solar'),
      y: +text('nyY') || +text('yy'), m: +text('nyM') || +text('mm'), d: +text('nyD') || +text('dd'),
      time: time, unknownTime: unknown, leap: checked('nyLeap') || checked('leap'),
      city: selectedText('city') || '서울', gender: checked('mal') ? 'male' : 'female'
    };
    var qs = [1, 2, 3].map(function (i) { return text('q' + i); }).filter(Boolean);
    var topic = (typeof window.G === 'string' && window.G) ? window.G : null;
    return {
      birth: birth,
      topic: topic,
      statusLabel: selectedText('sta') || undefined,
      questions: qs,
      customerName: text('nm') || undefined,
      dreamText: text('dreamText') || undefined
    };
  }

  function ensureStyle() {
    if (document.getElementById('pjck-style')) return;
    var st = document.createElement('style');
    st.id = 'pjck-style';
    st.textContent = ''
      + '#pjck-ov{position:fixed;inset:0;z-index:99999;background:rgba(4,6,16,.72);display:flex;align-items:center;justify-content:center;padding:16px;font-family:Pretendard,Pretendard Variable,"Noto Sans KR",sans-serif}'
      + '#pjck-ov .bx{width:100%;max-width:420px;background:#141c3d;color:#f3ead7;border:1px solid rgba(231,198,128,.35);border-radius:16px;padding:20px 18px}'
      + '#pjck-ov h3{font-size:18px;margin:0 0 4px;font-family:"Gowun Batang","Noto Serif KR",serif;color:#fbf3de}'
      + '#pjck-ov p{font-size:13px;color:#a9b4d6;margin:0 0 14px;line-height:1.6}'
      + '#pjck-ov button.pay{display:block;width:100%;margin:8px 0;padding:14px;border-radius:12px;border:1px solid rgba(231,198,128,.4);background:rgba(231,198,128,.1);color:#f4d58a;font-weight:800;font-size:16px;cursor:pointer}'
      + '#pjck-ov button.pay.primary{background:linear-gradient(135deg,#e7c680,#f4d58a);color:#1a1408}'
      + '#pjck-ov button.close{background:none;border:0;color:#a9b4d6;font-size:13px;cursor:pointer;margin-top:8px;padding:6px}'
      + '#pjck-ov .err{color:#ff9c9c;font-size:13px;margin-top:10px;white-space:pre-wrap}';
    document.head.appendChild(st);
  }

  var sdkLoading = null;
  function loadSdk(url) {
    if (window.PortOne && window.PortOne.requestPayment) return Promise.resolve(window.PortOne);
    if (sdkLoading) return sdkLoading;
    sdkLoading = new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = url;
      s.onload = function () { resolve(window.PortOne); };
      s.onerror = function () { reject(new Error('PortOne SDK를 불러오지 못했어요.')); };
      document.head.appendChild(s);
    });
    return sdkLoading;
  }

  function payWithMethod(cfg, order, method, modal) {
    var payMethod = method.id;
    var payload = order._payload;
    function fail(msg) {
      var e = modal.querySelector('.err');
      if (e) { e.hidden = false; e.textContent = msg; }
    }
    if (cfg.mode === 'mock') {
      // 로컬 개발: 서버 내장 모의 PG
      return fetch(API_BASE + '/api/mock/payments', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ paymentId: order.paymentId, outcome: 'paid', method: payMethod })
      }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (x) { if (!x.ok) throw new Error(x.j.error ? x.j.error.message : '모의 결제 실패'); });
    }
    var channelKey = cfg.channels && cfg.channels[payMethod];
    if (!cfg.storeId || !channelKey) return Promise.reject(new Error('결제 설정이 아직 준비되지 않았어요.'));
    return loadSdk(cfg.paymentWindow.sdkUrl).then(function (PortOne) {
      var req = Object.assign({
        storeId: cfg.storeId, channelKey: channelKey, paymentId: order.paymentId,
        orderName: order.productName, totalAmount: order.amount, currency: 'KRW'
      }, method.portone);
      return PortOne.requestPayment(req).then(function (res) {
        if (!res || res.code) {
          return fetch(API_BASE + '/api/payments/fail', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ paymentId: order.paymentId, code: (res && res.code) || 'CLIENT_CANCEL', message: (res && res.message) || '결제 취소' })
          }).catch(function () {}).then(function () { throw new Error((res && res.message) || '결제가 취소되었어요.'); });
        }
        return res;
      });
    });
  }

  function openModal(cfg, order, opts, modal, closeModal) {
    modal.querySelectorAll('button.pay').forEach(function (btn) { btn.disabled = true; });
    var method = null;
    var chosen = modal._chosenMethod;
    payWithMethod(cfg, order, chosen, modal)
      .then(function () {
        return fetch(API_BASE + '/api/payments/complete', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ paymentId: order.paymentId })
        }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); });
      })
      .then(function (x) {
        if (!x.ok) throw new Error(x.j.error ? (x.j.error.code + ' · ' + x.j.error.message) : '결제 검증에 실패했어요.');
        closeModal();
        if (typeof opts.onPaid === 'function') opts.onPaid(x.j.order);
        if (cfg.mode !== 'mock' && opts.redirect !== false) window.location.href = x.j.order.reportUrl;
      })
      .catch(function (e) {
        modal.querySelectorAll('button.pay').forEach(function (btn) { btn.disabled = false; });
        var el = modal.querySelector('.err');
        if (el) { el.hidden = false; el.textContent = (e && e.message) ? e.message : '결제에 실패했어요.'; }
      });
  }

  function start(opts) {
    opts = opts || {};
    var productId = opts.productId;
    if (!productId) { alert('상품을 먼저 골라 주세요.'); return; }
    getConfig().then(function (cfg) {
      var prod = (cfg.products || []).filter(function (p) { return p.id === productId; })[0];
      if (!prod) { alert('없는 상품이에요.'); return; }
      var fromPage = collectFromPage();
      var isTopicProduct = ['topic_990', 'topic_9900', 'topic_19800'].indexOf(productId) >= 0;
      var isDreamProduct = productId === 'dream_990';
      var payload = {
        productId: productId,
        topic: isTopicProduct ? (opts.topic || fromPage.topic) : undefined,
        questions: isTopicProduct ? (opts.questions || fromPage.questions).slice(0, prod.questions) : [],
        statusLabel: opts.statusLabel || fromPage.statusLabel,
        customerName: opts.customerName || fromPage.customerName,
        birth: opts.birth || fromPage.birth
      };
      if (isDreamProduct) payload.dream = opts.dream || { text: (fromPage.dreamText || '').trim(), emotion: (opts.dream && opts.dream.emotion) || null };
      if (isTopicProduct) {
        if (!payload.topic) { alert('갈래를 먼저 골라 주세요.'); return; }
        if (prod.questions > 0 && payload.questions.length !== prod.questions) { alert('질문 ' + prod.questions + '개를 모두 적어 주세요.'); return; }
      }
      if (isDreamProduct && !(payload.dream && payload.dream.text)) { alert('꾼 꿈 내용을 적어 주세요.'); return; }
      if (!payload.birth.y || !payload.birth.m || !payload.birth.d) { alert('생년월일을 모두 넣어 주세요.'); return; }
      if (!payload.birth.unknownTime && !payload.birth.time) { alert("태어난 시각을 넣거나 '시각을 몰라요'를 골라 주세요."); return; }

      ensureStyle();
      var modal = document.createElement('div');
      modal.id = 'pjck-ov';
      modal.innerHTML = '<div class="bx" role="dialog" aria-modal="true" aria-label="결제수단 선택">'
        + '<h3>' + prod.name + '</h3>'
        + '<p>' + prod.price.toLocaleString('ko-KR') + '원 · 원하는 결제수단을 고르면 결제창이 열려요.'
        + (cfg.mode === 'mock' ? ' (로컬 모의 결제 모드)' : '') + '</p>'
        + cfg.payMethods.map(function (m, i) {
            return '<button type="button" class="pay' + (i === 0 ? ' primary' : '') + '" data-m="' + m.id + '">' + m.label + '로 결제</button>';
          }).join('')
        + '<p class="err" hidden></p>'
        + '<button type="button" class="close">닫기</button></div>';
      document.body.appendChild(modal);
      function closeModal() { if (modal.parentNode) modal.parentNode.removeChild(modal); }
      modal.querySelector('button.close').addEventListener('click', closeModal);
      modal.addEventListener('click', function (ev) {
        if (ev.target === modal) { closeModal(); return; }
        var b = ev.target.closest('button.pay');
        if (!b) return;
        var method = (cfg.payMethods || []).filter(function (m) { return m.id === b.dataset.m; })[0];
        if (!method) return;
        modal._chosenMethod = method;
        modal.querySelectorAll('button.pay').forEach(function (x) { x.disabled = true; });
        var body = Object.assign({ payMethod: method.id }, payload);
        body.idempotencyKey = idemKey(body);
        fetch(API_BASE + '/api/orders', {
          method: 'POST', headers: { 'Content-Type': 'application/json', 'Idempotency-Key': body.idempotencyKey },
          body: JSON.stringify(body)
        }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
          .then(function (x) {
            if (!x.ok) throw new Error(x.j.error ? x.j.error.message : '주문을 만들지 못했어요.');
            var order = x.j.order;
            if (order.status === 'paid' && (order.pdfStatus === 'ready' || order.screenStatus === 'ready')) { closeModal(); if (opts.onPaid) opts.onPaid(order); return; }
            order._payload = payload;
            openModal(cfg, order, opts, modal, closeModal);
          })
          .catch(function (e) {
            modal.querySelectorAll('button.pay').forEach(function (x) { x.disabled = false; });
            var el = modal.querySelector('.err');
            if (el) { el.hidden = false; el.textContent = (e && e.message) ? e.message : '주문에 실패했어요.'; }
          });
      });
    }).catch(function (e) { alert('결제 설정을 불러오지 못했어요: ' + (e && e.message ? e.message : e)); });
  }

  window.PJCheckout = { start: start, collectFromPage: collectFromPage, getConfig: getConfig };
})();
