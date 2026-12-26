# -*- coding: utf-8 -*-
"""PDF 3부 → 표지(1쪽)·목차(2쪽)·6쪽 캡처 PNG + txt 복사."""
import pathlib
import shutil
import fitz

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v3-2026-12-26')
SRV = W / 'qa/srv'
CAP = W / 'qa/captures'
TXT = W / 'qa/txt'
CAP.mkdir(parents=True, exist_ok=True)
TXT.mkdir(parents=True, exist_ok=True)

KEYS = ['dating', 'married', 'baby_natural']
for k in KEYS:
    pdfs = list(SRV.glob(f'status_map_v3_{k}_*.pdf'))
    assert len(pdfs) == 1, pdfs
    doc = fitz.open(str(pdfs[0]))
    for pno, tag in ((1, 'p01_cover'), (2, 'p02_toc'), (6, 'p06_p06')):
        pix = doc[pno - 1].get_pixmap(dpi=110)
        out = CAP / f'status_map_v3_{k}_{tag}.png'
        pix.save(str(out))
        print(out.name, pix.width, pix.height, out.stat().st_size)
    doc.close()
    src = W / f'qa/status_map_v3_{k}.txt'
    shutil.copyfile(src, TXT / f'status_map_v3_{k}.txt')
print('done')
