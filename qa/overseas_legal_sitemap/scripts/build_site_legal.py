# -*- coding: utf-8 -*-
"""해외(JA/EN) 환불·약관·개인정보 6장 + sitemap.xml 추가 사본 생성 · 2026-12-27 overseas_legal_sitemap.

입력
  · inputs/terms_privacy_ja_en.json  md5 a13a9934c5144fdbde402e789de651d6 (클로드 1586608653232902254)
  · inputs/mail_refund_ja_en.json    md5 ad63a11ee315654e968e3621bd240c55 (v6 최신 · お届けした日から / from the day we deliver)
  · inputs/refund.ja.html · refund.en.html  (overseas-server-v6 out/site 그대로 · md5 957341b4… / 9de0d523…)
  · base/sitemap.xml                 라이브 KO 4항목 원본 (md5 43360f45…)
  · base/index_v4_answer_first.html  md5 504b80be… (newyear_lang_v4.zip 의 기준 원본)
  · out/site/index.ja.html · index.en.html  이미 빌드된 사본(v4 zip 의 build_ny_lang.py)

출력
  · out/site/refund.ja.html · refund.en.html   (v6 그대로 복사)
  · out/site/terms.ja.html · terms.en.html · privacy.ja.html · privacy.en.html  (신규)
  · out/site/sitemap.xml  (KO 4항목 원문 그대로 + JA/EN 8 URL 추가)
  · qa/legal_pages_manifest.json · qa/sitemap_check.json
"""
import hashlib
import html
import json
import pathlib
import re

W = pathlib.Path('/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27')
IN = W / 'inputs'
BASE = W / 'base'
OUT = W / 'out' / 'site'
QA = W / 'qa'
OUT.mkdir(parents=True, exist_ok=True)
QA.mkdir(parents=True, exist_ok=True)

BRAND = {'ja': '八字結', 'en': 'Paljagyeol'}
BIZ = {
    'biz_name': {'ja': '八字結', 'en': 'Paljagyeol'},
    'biz_rep': {'ja': '인형준', 'en': '인형준'},
    'biz_reg': {'ja': '244-05-03811', 'en': '244-05-03811'},
    'biz_addr': {'ja': '경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호(구갈동, 기흥역 파크푸르지오)',
                 'en': '경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호(구갈동, 기흥역 파크푸르지오)'},
    'biz_mail_order': {'ja': '제2026-용인기흥-02112호', 'en': '제2026-용인기흥-02112호'},
    'biz_host': {'ja': 'iwinv(스마일서브)', 'en': 'iwinv(스마일서브)'},
}
CONTACT_EMAIL = 'ehdxo9518@gmail.com'
DATE_TEXT = {'ja': '2026年12月27日', 'en': 'December 27, 2026'}

# refund.ja/en 과 0바이트 같은 헤드·CSS (overseas_server_v3 템플릿 refund.html ja/en 분기 그대로)
HEAD_CSS = ('<style>:root{color-scheme:dark}body{margin:0;background:#0b1020;color:#f0e4dc;'
            'font:17px/1.75 "Noto Sans KR","Noto Sans JP",sans-serif;word-break:normal;'
            'overflow-wrap:break-word}main{max-width:620px;margin:auto;padding:28px 22px 64px}'
            'a{color:#f4cd88}main>a{display:inline-block;padding:10px 12px 10px 0}'
            'h1{font:700 31px/1.3 Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif;margin:14px 0 24px}'
            'h2{font-size:19px;color:#f4cd88;margin:28px 0 4px}p{margin:0}'
            'ul{margin:6px 0 0;padding-left:20px}li{margin:4px 0}'
            'small{display:block;margin-top:36px;color:#cdbdb4;font-size:15px}'
            '.nw{white-space:nowrap}.box,.contact,.biz{word-break:normal;overflow-wrap:break-word;'
            'overflow-wrap:break-word}.biz{list-style:none;padding-left:0;margin:4px 0 0}'
            '.biz li{margin:2px 0}</style>')
FONTS_LINK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
              'family=Hahmlet:wght@500;700&family=Noto+Sans+JP:wght@400;600;700;800'
              '&family=Noto+Sans+KR:wght@400;600;700;800&display=swap">')

PH = re.compile(r'\{([a-zA-Z0-9_]+)\}')


def md5(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def fill(text: str, lang: str, link_contact: bool = False) -> str:
    """{contact} · {biz_*} 자리표시자 채우기 (HTML 이스케이프 포함) · {date} 는 나중에 채운다."""
    safe = html.escape(text, quote=False)
    def rep2(m):
        k = m.group(1)
        if k == 'contact':
            e = html.escape(CONTACT_EMAIL)
            return f'<a href="mailto:{e}">{e}</a>' if link_contact else e
        if k in BIZ:
            return html.escape(BIZ[k][lang], quote=False)
        if k == 'date':
            return m.group(0)
        raise KeyError(f'unknown placeholder {{{k}}}')
    return PH.sub(rep2, safe)


def render_legal(doc: str, lang: str, d: dict, refund_labels: dict) -> str:
    """terms/privacy ja/en 정적 페이지 — refund.ja/en 과 같은 헤드·CSS·폰트."""
    brand = BRAND[lang]
    title = f'{brand} {d["title"]}'
    back = html.escape(d['back'])
    bi = 'ja' if lang == 'ja' else 'en'
    sep = '：' if lang == 'ja' else ': '
    body = []
    body.append(f'<a href="index.{lang}.html">{back}</a>')
    body.append(f'<h1>{html.escape(d["title"])}</h1>')
    biz_done = False
    for sec in d['sections']:
        h, parts = sec[0], sec[1]
        body.append(f'<h2>{html.escape(h)}</h2>')
        rows = []
        for p in parts:
            if p.strip() == '{contact}':
                rows.append(f'<p class="contact">{fill(p, lang, link_contact=True)}</p>')
            elif '{biz_' in p:
                rows.append(('<li>' + fill(p, lang) + '</li>'))
            else:
                rows.append(f'<p>{fill(p, lang)}</p>')
        if rows and rows[0].startswith('<li>'):
            biz_done = True
            body.append('<ul class="biz" data-i18n-excuse="s10-ko-values">\n' + '\n'.join(rows) + '\n</ul>')
        else:
            body.extend(rows)
    small = fill(d['small'], lang).replace('{date}', DATE_TEXT[lang])
    body.append(f'<small>{small}</small>')
    # 하단 링크 (KO terms/privacy 와 같은 구성)
    if doc == 'terms':
        body.append(f'<a href="refund.{lang}.html">{html.escape(refund_labels["refund"])}</a>'
                    f'<a href="privacy.{lang}.html">{html.escape(refund_labels["privacy"])}</a>')
    else:
        body.append(f'<a href="terms.{lang}.html">{html.escape(refund_labels["terms"])}</a>'
                    f'<a href="refund.{lang}.html">{html.escape(refund_labels["refund"])}</a>')
    assert biz_done
    return ('<!DOCTYPE html>\n'
            f'<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{html.escape(title)}</title>\n\n'
            f'{FONTS_LINK}\n{HEAD_CSS}\n</head>\n<body><main>\n'
            + '\n'.join(body) +
            '\n</main></body></html>\n')


def main():
    tp = json.loads((IN / 'terms_privacy_ja_en.json').read_text(encoding='utf-8'))
    mr = json.loads((IN / 'mail_refund_ja_en.json').read_text(encoding='utf-8'))
    man = {'inputs': {}, 'pages': {}}
    for fn in ('terms_privacy_ja_en.json', 'mail_refund_ja_en.json', 'refund.ja.html', 'refund.en.html',
               'newyear_lang_v4.zip', 'claude_msg_v4.json', 'overseas_first.png'):
        p = IN / fn
        man['inputs'][fn] = {'md5': md5(p.read_bytes()), 'bytes': p.stat().st_size}

    # 1) refund.ja/en — v6 그대로 복사 + 하단 링크 2곳만 같은 언어(terms/privacy.{lang}.html)로 교체
    #    (v6 템플릿 refund.html ja/en 분기는 terms.html·privacy.html 고정 → 한국어 문서로 간다 · 사본에서 고침)
    for lg in ('ja', 'en'):
        src = IN / f'refund.{lg}.html'
        data = src.read_bytes()
        s = data.decode('utf-8')
        assert '<a href="terms.html">' in s and '<a href="privacy.html">' in s
        s2 = s.replace('<a href="terms.html">', f'<a href="terms.{lg}.html">').replace('<a href="privacy.html">', f'<a href="privacy.{lg}.html">')
        data2 = s2.encode('utf-8')
        (OUT / f'refund.{lg}.html').write_bytes(data2)
        man['pages'][f'refund.{lg}.html'] = {
            'md5': md5(data2), 'bytes': len(data2),
            'origin': f'inputs/refund.{lg}.html (overseas-server-v6 out/site 그대로) + 하단 링크 2곳 같은 언어로 교체',
            'v6_md5': md5(data), 'v6_bytes': len(data),
            'link_patch': [['terms.html', f'terms.{lg}.html'], ['privacy.html', f'privacy.{lg}.html']],
            'only_2_links_changed': s2.replace(f'terms.{lg}.html', 'terms.html').replace(f'privacy.{lg}.html', 'privacy.html') == s,
        }

    # 2) terms/privacy 4장 신규
    for lang in ('ja', 'en'):
        labels = {
            'terms': mr[lang]['refund.link.terms'],
            'privacy': mr[lang]['refund.link.privacy'],
            'refund': mr[lang]['refund.h1'],
        }
        for doc in ('terms', 'privacy'):
            out = render_legal(doc, lang, tp[lang][doc], labels).encode('utf-8')
            fn = f'{doc}.{lang}.html'
            (OUT / fn).write_bytes(out)
            man['pages'][fn] = {'md5': md5(out), 'bytes': len(out), 'origin': 'inputs/terms_privacy_ja_en.json'}

    # 3) sitemap.xml — KO 4항목 원문 그대로 + JA/EN 8 URL 추가
    live = (BASE / 'sitemap.xml').read_text(encoding='utf-8')
    m = re.search(r'</urlset>\s*$', live)
    assert m, 'sitemap closing tag not found'
    head = live[:m.start()]
    new_urls = [
        'https://paljagyeol.com/index.ja.html',
        'https://paljagyeol.com/terms.ja.html',
        'https://paljagyeol.com/refund.ja.html',
        'https://paljagyeol.com/privacy.ja.html',
        'https://paljagyeol.com/index.en.html',
        'https://paljagyeol.com/terms.en.html',
        'https://paljagyeol.com/refund.en.html',
        'https://paljagyeol.com/privacy.en.html',
    ]
    add = ''.join(f'<url><loc>{u}</loc></url>' for u in new_urls)
    sm = head + add + '</urlset>\n'
    (OUT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    man['sitemap'] = {
        'md5': md5(sm.encode()), 'bytes': len(sm.encode()),
        'ko_prefix_identical': sm.startswith(head) and (BASE / 'sitemap.xml').read_text(encoding='utf-8').startswith(head),
        'ko_urls': re.findall(r'<loc>([^<]+)</loc>', head),
        'added_urls': new_urls,
    }
    (QA / 'legal_pages_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(man, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
