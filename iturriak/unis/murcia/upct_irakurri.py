#!/usr/bin/env python3
"""UPCT: "Notas de corte" orria (admision.upct.es/pruebas-de-acceso/notas-de-corte) → upct_ebakiak.json.

Erabilera: python3 upct_irakurri.py

UPCTk "lista 1" (uztaileko lehen esleipena) baino ez du argitaratzen urte guztietarako; orriak urtero ordezten dira, eta
aurreko urteak Wayback Machine-ren kopietatik hartzen dira (upct_html/):
  2026/27: notas_corte_2026-12-03.html (orri bizia), 2025/26: wayback_20251208.html,
  2024/25 eta 2023/24: wayback_20241112.html ("lista 1 - 2024/25" eta "lista 1 - 2023/24").
Irteera: {urtea: {izen normalizatua: {code?, n, v}}}; v = kupo orokorreko nota (5 = plaza libreak).
"""
import html, json, os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
# (urtea, fitxategia, taularen goiburua)
FILES = [('2026', 'notas_corte_2026-12-03.html', r'lista 1 - plazo 1'), ('2025', 'wayback_20251208.html', r'lista 1 - 2025-26'),
         ('2024', 'wayback_20241112.html', r'lista 1 - 2024/25'), ('2023', 'wayback_20241112.html', r'lista 1 - 2023/24')]


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def text(path):
    t = open(path, errors='ignore').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    t = re.sub(r'\s+', ' ', t)
    t = re.sub(r'</t[dh]>', ' | ', t)
    t = re.sub(r'</tr>|<h\d', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return '\n'.join(re.sub(r'\s+', ' ', l).strip() for l in t.splitlines())


def main():
    out = {}
    for y, f, head in FILES:
        T = text(os.path.join(HERE, 'upct_html', f))
        m = re.search(r'(?i)notas de corte ' + head, T)
        assert m, (f, head)
        seg = T[m.end():]
        nxt = re.search(r'(?i)notas de corte lista \d', seg)
        seg = seg[:nxt.start()] if nxt else seg
        D = {}
        for line in seg.splitlines():
            cells = [c.strip() for c in line.split('|')]
            while cells and not cells[0]:
                cells.pop(0)
            if len(cells) < 2:
                continue
            if re.fullmatch(r'\d{3}', cells[0]):
                code, name, vals = cells[0], cells[1], cells[2:]
            else:
                code, name, vals = None, cells[0], cells[1:]
            if not re.search(r'(?i)grado|programa|doble', name) or not vals:
                continue
            v = vals[0].replace(',', '.')
            if not re.fullmatch(r'\d+(\.\d+)?', v):
                continue
            D[name] = {'code': code, 'v': float(v)}
        out[y] = D
        print(y, len(D), 'gradu')
    json.dump(out, open(os.path.join(HERE, 'upct_ebakiak.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
