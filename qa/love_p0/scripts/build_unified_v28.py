# -*- coding: utf-8 -*-
"""unified_v28 — 연애(love) P0 6상태 버그 수정 (2026-12-26 · 라이브 무변경).

기준 : inputs/topic_maker_v2.unified_v27.html (md5 4491ad2c9ac2d56fd41f14e575bc2817)
출력 : build/topic_maker_v2.unified_v28.html

적용:
 1. love-ph1 / love-ph2 앵커 대체 — 상태별 옛 얼굴/장소 제목(dating·breakup·married)도 찾도록
 2. isOldAdvice(love): 옛 얼굴 쪽 「내게 편한 사람의 모습」·「배우자 자리로 보는 곁의 사람」도 제거
    → 전 상태 그림·그래프 13쪽(19,800=41 · 9,900=33) 일치
 3. TOC_MAP(love) 묶음 2: 상태별 얼굴/장소 제목 추가
    («내게 편한 사람의 분위기»·«우리 둘의 분위기»·«둘이 가 보면 좋은 곳»·«마음을 쉬게 할 곳»)
"""
import hashlib, pathlib, sys

W = pathlib.Path('/workspace/work/paljagyeol/love-p0-2026-12-26')
SRC = W / 'inputs/topic_maker_v2.unified_v27.html'
DST = W / 'build/topic_maker_v2.unified_v28.html'
EXPECT_SRC = '4491ad2c9ac2d56fd41f14e575bc2817'


def md5(b):
    return hashlib.md5(b).hexdigest()


def rep(h, old, new, label, count=1):
    c = h.count(old)
    assert c == count, (label, 'count', c, 'expected', count, repr(old[:100]))
    return h.replace(old, new)


def main():
    sb = SRC.read_bytes()
    assert md5(sb) == EXPECT_SRC, md5(sb)
    h = sb.decode('utf-8')

    # ---------- 1) love-ph1 · love-ph2 앵커 대체 ----------
    old = "insBefore(findP('내 인연의 분위기'), byK, ['한판','나','자리'], 'love-ph1');"
    new = ("insBefore(findP('내 인연의 분위기')||findP('내게 편한 사람의 분위기')||findP('우리 둘의 분위기'),"
           " byK, ['한판','나','자리'], 'love-ph1');")
    h = rep(h, old, new, 'love-ph1 anchor')
    old = "insBefore(findP('인연이 있는 곳'), byK, ['별'], 'love-ph2');"
    new = ("insBefore(findP('인연이 있는 곳')||findP('둘이 가 보면 좋은 곳')||findP('마음을 쉬게 할 곳'),"
           " byK, ['별'], 'love-ph2');")
    h = rep(h, old, new, 'love-ph2 anchor')
    print('1) love-ph1/love-ph2 anchor fallback')

    # ---------- 2) isOldAdvice(love) 옛 얼굴 쪽 정리 ----------
    old = ("      if(h==='타고난 결 · 사랑할 때의 나'||h==='타고난 결 · 반복되는 모습'||h==='내 인연은 어떤 사람일까') return true;")
    new = ("      if(h==='타고난 결 · 사랑할 때의 나'||h==='타고난 결 · 반복되는 모습'||h==='내 인연은 어떤 사람일까'"
           "||h==='내게 편한 사람의 모습'||h==='배우자 자리로 보는 곁의 사람') return true;")
    h = rep(h, old, new, 'love isOldAdvice old face')
    print('2) isOldAdvice love state old face page')

    # ---------- 3) TOC_MAP love 묶음 2 상태별 제목 ----------
    old = "      '내 인연의 분위기':2,'인연의 별':2,'인연이 있는 곳':2,'방위 지도':2,'이날 약속 잡아요':2,"
    new = ("      '내 인연의 분위기':2,'인연의 별':2,'인연이 있는 곳':2,"
           "'내게 편한 사람의 분위기':2,'우리 둘의 분위기':2,'둘이 가 보면 좋은 곳':2,'마음을 쉬게 할 곳':2,"
           "'방위 지도':2,'이날 약속 잡아요':2,")
    h = rep(h, old, new, 'love TOC_MAP group2')
    print('3) TOC_MAP love group2 state titles')

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(h.encode('utf-8'))
    print('OUT', DST, md5(DST.read_bytes()), DST.stat().st_size)


if __name__ == '__main__':
    main()
