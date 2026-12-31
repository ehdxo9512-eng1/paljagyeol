# -*- coding: utf-8 -*-
"""v36(277a2fce, 클로드 01:03 공유) + cp20_price_emphasis 합본 빌드 — 최종 합본(배포 후보).

v36 = v35(신년 버튼 위 로그인 유도 #cpny) + 5872줄 "신년운세는 한국에서 태어난 시각을 기준으로 봐요" 한 줄.
바탕 라이브 98ede735 · md5 277a2fce5d3a8d8368c28f4ccc0feab2 · 1,204,541B.
v36의 변경 5곳(5872 문구, 8453 끝 #cpny CSS, 8488–8491 ny(), 8499 클릭, 8504 __cpBack) 중
cp20 패치와 겹치는 ny() 한 곳만 합쳐서 한 함수로 만들고 나머지는 그대로 둔다.
"""
import hashlib
import pathlib
import sys

WD = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WD / "scripts"))
import build_variant as BV  # noqa: E402

SRC = WD / "src" / "v36_index.html"
OUT = WD / "variant_cp20_price_emphasis_on_v36.html"
OUT_INDEX = WD / "qa_upload" / "index.html"
EXPECT_MD5 = "277a2fce5d3a8d8368c28f4ccc0feab2"

V36_NY = (
    'function ny(){var B=$("nyBuy"),L=$("cpny");\n'
    ' if(!B||!C||C.state!=="none"){if(L)L.remove()}\n'
    ' else if(!L||L.nextElementSibling!==B){if(L)L.remove();L=document.createElement("div");L.id="cpny";L.className="cpbx";L.innerHTML=\'<b>카카오 로그인하면 <em>20%</em> 할인</b><p>보던 풀이는 그대로 있어요.</p><button type="button" class="cpgo"><svg aria-hidden="true"><use href="#pj-ic-kakao"/></svg><span>로그인하고 할인받기</span></button>\';B.parentNode.insertBefore(L,B)}\n'
    ' var t=B&&item(B.getAttribute("data-url"));if(!t)return;var x="쿠폰가 "+won(t.amount)+"원으로 펼쳐 보기";if(B.textContent!==x)B.textContent=x;var d=$("nyDockGo"),y=won(t.amount)+"원 내용 보기";if(d&&/내용 보기$/.test(d.textContent)&&d.textContent!==y)d.textContent=y}\n'
)

# v36 ny() 앞 3줄(#cpny none 블록)은 그대로 + ready/none 조건 안내(cp20ny)를 한 함수로 합침
MERGED_NY = (
    'function ny(){var B=$("nyBuy"),L=$("cpny");\n'
    ' if(!B||!C||C.state!=="none"){if(L)L.remove()}\n'
    ' else if(!L||L.nextElementSibling!==B){if(L)L.remove();L=document.createElement("div");L.id="cpny";L.className="cpbx";L.innerHTML=\'<b>카카오 로그인하면 <em>20%</em> 할인</b><p>보던 풀이는 그대로 있어요.</p><button type="button" class="cpgo"><svg aria-hidden="true"><use href="#pj-ic-kakao"/></svg><span>로그인하고 할인받기</span></button>\';B.parentNode.insertBefore(L,B)}\n'
    ' if(!B)return;var u=B.getAttribute("data-url"),t=item(u),d=deal(u),p=B.parentNode&&B.parentNode.querySelector(".cp20ny"),anchor=(C&&C.state==="none"&&L)||B;\n'
    ' if(d&&d.cond){if(!p){p=document.createElement("p");p.setAttribute("role","note");B.parentNode.insertBefore(p,anchor)}p.className="cp20ny cp20cond";if(p.nextElementSibling!==anchor)B.parentNode.insertBefore(p,anchor);var h=cmpHtml(d);if(p.innerHTML!==h)p.innerHTML=h;if(p.hidden)p.hidden=false;return}\n'
    ' if(!t){if(p)p.hidden=true;return}var x=(d?d.p+"% 할인가 ":"쿠폰가 ")+won(t.amount)+"원으로 펼쳐 보기";if(B.textContent!==x)B.textContent=x;if(!p){p=document.createElement("p");p.setAttribute("role","note");B.parentNode.insertBefore(p,B)}p.className="cp20ny";if(p.nextElementSibling!==B)B.parentNode.insertBefore(p,B);var h2=cmpHtml(d);if(p.innerHTML!==h2)p.innerHTML=h2;if(p.hidden)p.hidden=false;var k=$("nyDockGo"),y=won(t.amount)+"원 내용 보기";if(k&&/내용 보기$/.test(k.textContent)&&k.textContent!==y)k.textContent=y}\n'
)


def main():
    raw = SRC.read_bytes()
    md5 = hashlib.md5(raw).hexdigest()
    if md5 != EXPECT_MD5:
        print("v36 MD5 MISMATCH", md5, file=sys.stderr)
        sys.exit(2)
    s = raw.decode("utf-8")
    steps = []
    for name, old, new in BV.STEPS:
        if name == "ny":
            steps.append(("ny-merged-v36", V36_NY, MERGED_NY))
        else:
            steps.append((name, old, new))
    s = BV.apply_steps(s, steps)
    OUT.write_bytes(s.encode("utf-8"))
    OUT_INDEX.parent.mkdir(exist_ok=True)
    OUT_INDEX.write_bytes(s.encode("utf-8"))
    out = OUT.read_bytes()
    print("merged on v36:", OUT.name, len(out), "bytes md5", hashlib.md5(out).hexdigest())
    print("qa upload copy:", OUT_INDEX.relative_to(WD), len(OUT_INDEX.read_bytes()))


if __name__ == "__main__":
    main()
