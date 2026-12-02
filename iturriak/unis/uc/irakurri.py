#!/usr/bin/env python3
"""Kantabriako Unibertsitateko (UC) ebaki-notak, 2022-2026 → ebakiak.json {urtea: [{name, p, jun, jul, sep, c, f}]}.

Iturria: UCren "Admisión" orriko "Notas de Corte Curso AAAA/AA" taula (kupo orokorra: ekaina, uztaila, iraila).
Urte bakoitzeko orria `web/`-n (2022-2025: Wayback-eko kopiak; 2026: zuzenean, 2026-12-02).
Nota prozesuaren amaierakoa da (azken onartua deialdi bakoitzean); 2025/26koa estatistiketako PDFarekin bat dator.

Bandera:
- ekaineko nota > 5 eta geroko deialdirik ez → `c` = ekainekoa;
- uztailean edo irailean 5 baino gehiago → ekainekoek ez zituzten plazak bete → `f: "E"`, `c` = azken deialdiko nota;
- bestela (5,000 edo hutsik) → `f: "*"`, `c: null` (eskatzaile guztiak sartu ziren).
"""
import html, json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = {'2022': 'admision_20221206101916.html', '2023': 'admision_20231208154247.html',
         '2024': 'admision_20250320013654.html', '2025': 'admision_20251216144027.html',
         '2026': 'admision_2026-12-02.html'}


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.stack, self.cell = [], [], None

    def handle_starttag(self, t, a):
        if t == 'table':
            self.stack.append([])
        elif t == 'tr' and self.stack:
            self.stack[-1].append([])
        elif t in ('td', 'th') and self.stack and self.stack[-1]:
            self.cell = []

    def handle_endtag(self, t):
        if t in ('td', 'th') and self.cell is not None and self.stack and self.stack[-1]:
            self.stack[-1][-1].append(re.sub(r'[\s​]+', ' ', ''.join(self.cell)).strip())
            self.cell = None
        elif t == 'table' and self.stack:
            self.tables.append(self.stack.pop())

    def handle_data(self, d):
        if self.cell is not None:
            self.cell.append(d)


def num(s):
    s = s.strip()
    if not s or s.startswith('-'):
        return None
    m = re.fullmatch(r'(\d{1,2}),(\d{3})', s)
    if not m:
        sys.exit(f'balio ezezaguna: {s!r}')
    return float(f'{m[1]}.{m[2]}')


def read(year, page):
    p = Tables()
    p.feed(open(os.path.join(HERE, 'web', page), encoding='utf-8', errors='ignore').read())
    T = [t for t in p.tables if any('Medicina' in ' '.join(r) for r in t)
         and any(re.search(r'\d,\d{3}', ' '.join(r)) for r in t)]
    if len(T) != 1:
        sys.exit(f'{year}: {len(T)} taula')
    head = T[0][1]
    if head[2:5] != ['JUNIO', 'JULIO', 'SEPTIEMBRE']:
        sys.exit(f'{year}: goiburua {head}')
    out = []
    for r in T[0][2:]:
        if len(r) < 5 or not r[0]:
            continue
        name = re.sub(r'\s+', ' ', r[0]).strip()
        jun, jul, sep = (num(x) for x in r[2:5])
        later = [v for v in (jul, sep) if v is not None]
        if any(v > 5 for v in later):
            c, f = [v for v in (jul, sep) if v is not None and v > 5][-1], 'E'
        elif jun is not None and jun > 5 and not later:
            c, f = jun, ''
        elif jun is not None and jun > 5:   # ekainean > 5, geroago 5,000 → ekainekoak guztiak sartu
            c, f = None, '*'
        else:
            c, f = None, '*'
        p_ = re.match(r'\d+', r[1])
        out.append({'name': name, 'p': int(p_[0]) if p_ else None, 'jun': jun, 'jul': jul, 'sep': sep, 'c': c, 'f': f})
    return out


def main():
    E = {y: read(y, f) for y, f in PAGES.items()}
    json.dump(E, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=0)
    for y, L in E.items():
        print(y, len(L), 'lerro;', sum(x['f'] == '' for x in L), 'nota,', sum(x['f'] == 'E' for x in L), 'E,',
              sum(x['f'] == '*' for x in L), '*')


if __name__ == '__main__':
    main()
