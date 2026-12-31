# -*- coding: utf-8 -*-
"""cp20_price_emphasis 변형 빌더 — 라이브 98ede735(무변경)에서 격리 시안 HTML만 만든다.

바꾸는 곳(전부 쿠폰 상태에 따라 JS가 그리는 부분):
  1) <style id="cp20cmp"> 추가 — 원가 취소선 → 할인가 + N% 할인 배지 + 절약 금액
  2) pjcpjs: OLD/PCT · deal() · cmpHtml() · __cpLbl 헬퍼
  3) pjcpjs cards(): 카드 가격 비교 줄(.cp20) + #buy "N% 할인가 X원 결제하기"
  4) pjcpjs ny(): 신년 오버레이 버튼 위 .cp20ny + 버튼 "N% 할인가 X원으로 펼쳐 보기"
  5) pjcpjs dock(): paydock 칩 취소선·할인가 + 선택 시 비교 줄(.cp20dk) + 버튼 "N% 할인가 X원 결제하러 가기"
  6) pjcpjs sheet(): "쿠폰가" → "N% 할인가"
  7) prUpd(): #buy 문구를 __cpLbl로 (깜빡임 0)

검수 조건 3개:
  ① 취소선 정가는 실제 판매 정가 4종(990/2,990/9,900/19,800원)만 (OLD 맵 밖이면 아무것도 안 그림)
  ② 확정 할인가("N% 할인가")는 쿠폰 ready 회원에게만. 로그인 전(none)에는 "로그인하면 792원"처럼 조건을 붙여 안내
  ③ 마감 시각·남은 개수 문구 0건 (우리가 추가하는 문구에 없음)
"""
import hashlib
import pathlib
import sys

WD = pathlib.Path(__file__).resolve().parent.parent
SRC = WD / "src" / "live_index.html"
OUT = WD / "variant_cp20_price_emphasis.html"
EXPECT_MD5 = "98ede735ded557c2756ff7af4a8147df"

CSS = """<style id="cp20cmp">
/* 20% 할인가 강조 — 원가 취소선 → 할인가 + N% 할인 배지 + 절약 금액 (쿠폰 ready/로그인 전 조건 안내에서만 JS가 붙인다) */
.cp20,.cp20ny,.cp20dk{display:flex;align-items:center;flex-wrap:nowrap;white-space:nowrap;min-width:0}
#lock #prcards .cp20 .cp20-old,#nyRes .cp20ny .cp20-old,#paydock .cp20dk .cp20-old{font:600 13px/1.2 "Pretendard Variable",Pretendard,"Noto Sans KR",sans-serif;color:#a99c94;text-decoration:line-through;text-decoration-thickness:1px;white-space:nowrap;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
#lock #prcards .cp20 .cp20-arr,#nyRes .cp20ny .cp20-arr,#paydock .cp20dk .cp20-arr{flex:none;font-size:11px;line-height:1;color:#b7a48b;font-style:normal}
#lock #prcards .cp20 .cp20-cond,#nyRes .cp20ny .cp20-cond,#paydock .cp20dk .cp20-cond{font:700 12.5px/1.2 "Pretendard Variable",Pretendard,"Noto Sans KR",sans-serif;color:#f4cd88;letter-spacing:-.02em;white-space:nowrap}
#lock #prcards .cp20 .cp20-now,#nyRes .cp20ny .cp20-now,#paydock .cp20dk .cp20-now{font:800 20px/1.15 "Pretendard Variable",Pretendard,"Noto Sans KR",sans-serif;color:#ffe3a6;letter-spacing:-.01em;white-space:nowrap;font-variant-numeric:tabular-nums}
#lock #prcards .cp20 .cp20-bdg,#nyRes .cp20ny .cp20-bdg,#paydock .cp20dk .cp20-bdg{flex:none;display:inline-flex;align-items:center;justify-content:center;height:20px;padding:1px 7px 0;box-sizing:border-box;border-radius:999px;background:linear-gradient(180deg,#f8de9f 0%,#e5bf87 100%);color:#1a1408;font:800 10.5px/1 "Pretendard Variable",Pretendard,"Noto Sans KR",sans-serif;font-style:normal;letter-spacing:-.02em;white-space:nowrap}
#lock #prcards .cp20 .cp20-bdg .cp20-pc,#nyRes .cp20ny .cp20-bdg .cp20-pc,#paydock .cp20dk .cp20-bdg .cp20-pc{letter-spacing:-.08em}
#lock #prcards .cp20 .cp20-bdg .cp20-bt,#nyRes .cp20ny .cp20-bdg .cp20-bt,#paydock .cp20dk .cp20-bdg .cp20-bt{letter-spacing:0;white-space:nowrap}
#lock #prcards .cp20 .cp20-save,#nyRes .cp20ny .cp20-save,#paydock .cp20dk .cp20-save{font:700 12px/1.2 "Pretendard Variable",Pretendard,"Noto Sans KR",sans-serif;color:#f4cd88;letter-spacing:-.01em;white-space:nowrap;font-variant-numeric:tabular-nums}
#lock #prcards .pc.cp20on>strong{display:none!important}
#lock #prcards .pc.cp20on>b .prec{position:static!important;left:auto!important;top:auto!important;margin:0 0 0 6px!important;vertical-align:middle!important}
#lock #prcards .cp20{grid-area:price;gap:3px}
#lock #prcards .cp20 .cp20-old{font-size:12.5px}
#nyRes .cp20ny{justify-content:center;gap:5px;margin:12px 0 0;padding:0}
#nyRes .cp20ny.cp20cond{margin:10px 0 2px}
#nyRes .cp20ny .cp20-bdg{padding-top:2px}
#paydock .cp20dk{justify-content:center;gap:4px;margin:7px 2px 0}
#paydock .cp20dk[hidden]{display:none}
#paydock .pdk-c strong.cp20cs{line-height:1.16}
#paydock .pdk-c strong.cp20cs s{display:block;margin:0 0 1px;font-size:10.5px;font-weight:600;line-height:1.2;color:#b7a89f;text-decoration:line-through;letter-spacing:-.01em}
@media(max-width:345px){
 #lock #prcards .cp20{gap:3px;flex-wrap:wrap;row-gap:2px}
 #lock #prcards .cp20 .cp20-old{font-size:11.5px}
 #lock #prcards .cp20 .cp20-cond{font-size:11px}
 #lock #prcards .cp20 .cp20-now{font-size:18px}
 #lock #prcards .cp20 .cp20-bdg{height:18px;font-size:9.5px;padding:1px 6px 0}
 #lock #prcards .cp20 .cp20-save{font-size:10.5px}
 #nyRes .cp20ny{gap:2px}
 #nyRes .cp20ny.cp20cond{flex-wrap:wrap;row-gap:2px}
 #nyRes .cp20ny .cp20-old{font-size:11.5px}
 #nyRes .cp20ny .cp20-arr{font-size:10px}
 #nyRes .cp20ny .cp20-cond{font-size:10.5px}
 #nyRes .cp20ny .cp20-now{font-size:19px}
 #nyRes .cp20ny .cp20-bdg{height:18px;font-size:9.5px;padding:1px 6px 0}
 #nyRes .cp20ny .cp20-save{font-size:10.5px}
 #paydock .cp20dk{gap:3px}
 #paydock .cp20dk .cp20-old{font-size:11.5px}
 #paydock .cp20dk .cp20-cond{font-size:11px}
 #paydock .cp20dk .cp20-now{font-size:17px}
 #paydock .cp20dk .cp20-bdg{height:18px;font-size:9.5px;padding:1px 6px 0}
 #paydock .cp20dk .cp20-save{font-size:10.5px}
 #paydock .pdk-c strong.cp20cs{font-size:13.5px}
 #paydock .pdk-c strong.cp20cs s{font-size:10px}
}
</style>
"""

HELPERS = """var OLD={"topic_990":990,"topic_9900":9900,"topic_19800":19800,"newyear_990":2990},PCT=20;
/* deal(): ready=서버가 준 할인가(확정) · none=로그인 전 조건 안내(정가×20%, "로그인하면" 문구 필수) · 그 외=null */
function deal(u){var k=(u&&OLD[u])?u:pid(u),o=OLD[k];if(!o||!C)return null;
 if(C.state==="ready"){var t=C.items&&C.items[k];if(!t||!(t.amount>0)||t.amount>=o||!/^https:\\/\\/www\\.latpeed\\.com\\//.test(t.url||""))return null;return {o:o,n:t.amount,s:o-t.amount,p:Math.round((o-t.amount)/o*100)}}
 if(C.state==="none"){var n=Math.round(o*(100-PCT)/100);return {o:o,n:n,s:o-n,p:PCT,cond:1}}
 return null}
function cmpHtml(d){return '<s class="cp20-old">'+won(d.o)+'원</s><span class="cp20-arr" aria-hidden="true">→</span>'+(d.cond?'<span class="cp20-cond">로그인하면</span>':'')+'<span class="cp20-now">'+won(d.n)+'원</span><em class="cp20-bdg"><span class="cp20-bt"><span class="cp20-pc">'+d.p+'%</span> 할인</span></em>'+(d.cond?'':'<span class="cp20-save">−'+won(d.s)+'원</span>')}
window.__cpLbl=function(u){var t=item(u);if(!t)return "";var d=deal(u);return (d&&!d.cond?d.p+'% 할인가 ':"")+won(t.amount)};
"""

OLD_EARLY = ' if(!P||!on()){if(b)b.remove();return}\n'
NEW_EARLY = ' if(!P||!on()){if(b)b.remove();if(P)[].forEach.call(P.querySelectorAll(".pc.cp20on"),function(c){c.classList.remove("cp20on");var g=c.querySelector(".cp20");if(g)g.remove()});return}\n'

OLD_CARDS = (
    ' [].forEach.call(P.querySelectorAll(".pc"),function(c){var t=item(U[+c.getAttribute("data-i")]),g=c.querySelector(".cpamt"),w=t?"쿠폰가 "+won(t.amount)+"원":"";\n'
    '  if(!w){if(g)g.remove();return}if(!g){g=document.createElement("span");g.className="cpamt";c.querySelector("strong").insertAdjacentElement("afterend",g)}if(g.textContent!==w)g.textContent=w});\n'
    ' var B=$("buy"),z=B&&B.getAttribute("data-url"),v=z&&item(z);if(v&&!B.disabled){var x=won(v.amount)+"원 결제하기";if(/결제하기$/.test(B.textContent)&&B.textContent!==x)B.textContent=x}}\n'
)
NEW_CARDS = (
    ' [].forEach.call(P.querySelectorAll(".pc"),function(c){var u=U[+c.getAttribute("data-i")],d=deal(u),g=c.querySelector(".cp20");\n'
    '  if(!d){c.classList.remove("cp20on");if(g)g.remove();return}c.classList.add("cp20on");if(!g){g=document.createElement("span");g.className="cp20";c.querySelector("strong").insertAdjacentElement("afterend",g)}var w=cmpHtml(d);if(g.innerHTML!==w)g.innerHTML=w;g.className="cp20"+(d.cond?" cp20cond":"")});\n'
    ' var B=$("buy"),z=B&&B.getAttribute("data-url"),v=z&&item(z);if(v&&!B.disabled){var x=((window.__cpLbl&&window.__cpLbl(z))||won(v.amount))+"원 결제하기";if(/결제하기$/.test(B.textContent)&&B.textContent!==x)B.textContent=x}}\n'
)

OLD_NY = 'function ny(){var B=$("nyBuy"),t=B&&item(B.getAttribute("data-url"));if(!t)return;var x="쿠폰가 "+won(t.amount)+"원으로 펼쳐 보기";if(B.textContent!==x)B.textContent=x;var d=$("nyDockGo"),y=won(t.amount)+"원 내용 보기";if(d&&/내용 보기$/.test(d.textContent)&&d.textContent!==y)d.textContent=y}\n'
NEW_NY = (
    'function ny(){var B=$("nyBuy");if(!B)return;var u=B.getAttribute("data-url"),t=item(u),d=deal(u),p=B.parentNode&&B.parentNode.querySelector(".cp20ny"),anchor=(C&&C.state==="none"&&$("cpny"))||B;\n'
    ' if(d&&d.cond){if(!p){p=document.createElement("p");p.setAttribute("role","note");B.parentNode.insertBefore(p,anchor)}p.className="cp20ny cp20cond";if(p.nextElementSibling!==anchor)B.parentNode.insertBefore(p,anchor);var h=cmpHtml(d);if(p.innerHTML!==h)p.innerHTML=h;if(p.hidden)p.hidden=false;return}\n'
    ' if(!t){if(p)p.hidden=true;return}var x=(d?d.p+"% 할인가 ":"쿠폰가 ")+won(t.amount)+"원으로 펼쳐 보기";if(B.textContent!==x)B.textContent=x;if(!p){p=document.createElement("p");p.setAttribute("role","note");B.parentNode.insertBefore(p,B)}p.className="cp20ny";if(p.nextElementSibling!==B)B.parentNode.insertBefore(p,B);var h2=cmpHtml(d);if(p.innerHTML!==h2)p.innerHTML=h2;if(p.hidden)p.hidden=false;var k=$("nyDockGo"),y=won(t.amount)+"원 내용 보기";if(k&&/내용 보기$/.test(k.textContent)&&k.textContent!==y)k.textContent=y}\n'
)

OLD_DOCK = 'function dock(){var P=$("prcards"),D=document.querySelector("#paydock .pdk-go"),s=P&&P.querySelector(\'.pc[aria-pressed="true"]\');if(!D||!s)return;var g=s.querySelector(".cpamt");if(!g)return;var x=g.textContent.replace("쿠폰가 ","")+" 결제하러 가기";if(/결제하러 가기$/.test(D.textContent)&&D.textContent!==x)D.textContent=x}\n'
NEW_DOCK = (
    'function dock(){var P=$("prcards"),pd=$("paydock");if(!P||!pd)return;var D=pd.querySelector(".pdk-go"),s=P.querySelector(\'.pc[aria-pressed="true"]\'),ready=C&&C.state==="ready";\n'
    ' var U=["https://www.latpeed.com/products/nmmWR","https://www.latpeed.com/products/gm68X","https://www.latpeed.com/products/3yJN5"];\n'
    ' [].forEach.call(pd.querySelectorAll(".pdk-c"),function(b,i){var d=ready?deal(U[i]):null,nm=["맛보기","고민 1개","고민 3개"][i],rec=b.querySelector("i")?"<i>추천</i>":"";\n'
    '  var h=d?\'<strong class="cp20cs"><s class="cp20-old">\'+won(d.o)+\'원</s>\'+won(d.n)+\'원</strong><span>\'+nm+\'</span>\'+rec:\'<strong>\'+won(OLD[pid(U[i])])+\'원</strong><span>\'+nm+\'</span>\'+rec;if(b.getAttribute("data-cp")!==h){b.setAttribute("data-cp",h);b.innerHTML=h}});\n'
    ' var dk=pd.querySelector(".cp20dk"),d=s?deal(U[+s.getAttribute("data-i")]):null;\n'
    ' if(D&&d){if(!dk){dk=document.createElement("p");dk.setAttribute("role","note");pd.insertBefore(dk,D)}dk.className="cp20dk"+(d.cond?" cp20cond":"");var h2=cmpHtml(d);if(dk.innerHTML!==h2)dk.innerHTML=h2;if(dk.hidden)dk.hidden=false;if(!d.cond){var x=d.p+"% 할인가 "+won(d.n)+"원 결제하러 가기";if(/결제하러 가기$/.test(D.textContent)&&D.textContent!==x)D.textContent=x}}else if(dk)dk.hidden=true}\n'
)

OLD_SHEET = 'var x=n+" · 쿠폰가 "+won(t.amount)+"원";'
NEW_SHEET = 'var dd=deal(m[n]),x=n+" · "+(dd&&!dd.cond?dd.p+"% 할인가 "+won(t.amount)+"원":"쿠폰가 "+won(t.amount)+"원");'

OLD_PRUP = 'b.textContent=(window.__cpAmt&&window.__cpAmt(prU[prSel])||prT[prSel])+"원 결제하기";'
NEW_PRUP = 'b.textContent=(window.__cpLbl&&window.__cpLbl(prU[prSel])||window.__cpAmt&&window.__cpAmt(prU[prSel])||prT[prSel])+"원 결제하기";'

OLD_ANCHOR = '<script id="pjcpjs">(function(){"use strict";\n'
NEW_ANCHOR = CSS + OLD_ANCHOR

OLD_CPURL = 'window.__cpUrl=function(u){var t=item(u);return t?t.url:""};\n'
NEW_CPURL = OLD_CPURL + HELPERS

STEPS = [
    ("anchor-style", OLD_ANCHOR, NEW_ANCHOR),
    ("helpers", OLD_CPURL, NEW_CPURL),
    ("early-cleanup", OLD_EARLY, NEW_EARLY),
    ("cards", OLD_CARDS, NEW_CARDS),
    ("ny", OLD_NY, NEW_NY),
    ("dock", OLD_DOCK, NEW_DOCK),
    ("sheet", OLD_SHEET, NEW_SHEET),
    ("prupd", OLD_PRUP, NEW_PRUP),
]


def apply_steps(s, steps):
    for name, old, new in steps:
        n = s.count(old)
        if n != 1:
            print("REPLACE COUNT != 1:", name, n, file=sys.stderr)
            sys.exit(3)
        s = s.replace(old, new)
    return s


def main():
    raw = SRC.read_bytes()
    md5 = hashlib.md5(raw).hexdigest()
    if md5 != EXPECT_MD5:
        print("LIVE SNAPSHOT MD5 MISMATCH", md5, file=sys.stderr)
        sys.exit(2)
    s = apply_steps(raw.decode("utf-8"), STEPS)
    OUT.write_bytes(s.encode("utf-8"))
    out = OUT.read_bytes()
    print("variant:", OUT.name, len(out), "bytes md5", hashlib.md5(out).hexdigest())
    print("live   :", len(raw), "bytes md5", md5)
    a = raw.decode("utf-8").split("\n")
    b = s.split("\n")
    print("lines live/variant:", len(a), len(b))


if __name__ == "__main__":
    main()
