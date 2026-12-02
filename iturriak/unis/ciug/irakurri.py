#!/usr/bin/env python3
"""CiUG (Galiza: UDC, USC, UVigo): "Notas de corte" (azken deialdia, kupo orokorra) → ebakiak.json.

Erabilera: python3 irakurri.py

Iturriak (pdf/):
  notas_corte_2022.pdf               2022/23 (CiUG, 2022-10-20): "Notas da última persoa convocada a matrícula";
                                     4 zifrako kodeak (1001, 2004p…) eta "E" atzizkia = ohiz kanpoko deialdiko ikaslea.
  notas_corte_3anos_2023-2025.pdf    2023/24, 2024/25, 2025/26 (CiUG, "Notas de corte 3 últimos anos", 2026-03):
                                     "Ord." / "Ext." + nota, urte bakoitza bere zutabean.
  notas_corte_2026.pdf               2026/27 (CiUG, 2026-11-19): "Xeral" zutabea (lehena) = kupo orokorra.
Kodea (5 zifra) gradu-gakoa da: lehen zifra = campusa (1 Ourense, 2 Pontevedra, 3 Vigo, 4 Santiago, 5 Lugo,
6 A Coruña, 7 Ferrol). 2022ko 4 zifrako kodea → ×10 (p → 0, v → 1).
Irteera: {urtea: {kodea: {n, kind: 'O'|'E', v}}}
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = lambda f: os.path.join(HERE, 'pdf', f)
NUM = r'(\d{1,2},\d{1,3})'


def layout(pdf, page=None):
    a = ['pdftotext', '-layout'] + (['-f', str(page), '-l', str(page)] if page else []) + [pdf, '-']
    return subprocess.run(a, capture_output=True, text=True).stdout


def npages(pdf):
    return int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))


def f(s):
    return float(s.replace(',', '.'))


def three_years():
    pdf = PDF('notas_corte_3anos_2023-2025.pdf')
    out = {'2023': {}, '2024': {}, '2025': {}}
    for p in range(1, npages(pdf) + 1):
        heads = None
        for line in layout(pdf, p).splitlines():
            if 'TITULACI' in line:
                heads = [(m.end(), '20' + m.group(1)) for m in re.finditer(r'20(\d\d)-\d\d', line)]
                continue
            m = re.match(r'\s*(\d{5})\s*[-–]\s*(.+?)(\s{2,}|$)', line)
            if not m:
                continue
            assert heads, line
            for v in re.finditer(r'(Ord|Ext)\.\s+' + NUM, line):
                y = min(heads, key=lambda h: abs(h[0] - v.end()))[1]
                assert abs(dict((b, a) for a, b in heads)[y] - v.end()) < 8, (line, v.group(0))
                out[y][m.group(1)] = {'n': m.group(2).strip(), 'kind': v.group(1)[0].replace('X', 'E'), 'v': f(v.group(2))}
    return out


def y2026():
    pdf, out = PDF('notas_corte_2026.pdf'), {}
    for p in range(1, npages(pdf) + 1):
        xe = None
        for line in layout(pdf, p).splitlines():
            if 'Xeral' in line and 'TITULACI' in line:
                xe = line.index('Xeral') + len('Xeral')
                continue
            m = re.match(r'\s*(\d{5})\s*[-–]\s*(.+?)(\s{2,}|$)', line)
            if not m:
                continue
            v = re.search(r'(Ord|Ext)\.\s+' + NUM, line)
            if not v or abs(v.end() - xe) > 8:   # Xeral zutabea hutsik
                print('  ?? 2026 Xeral gabe:', line.strip(), file=sys.stderr)
                continue
            out[m.group(1)] = {'n': m.group(2).strip(), 'kind': v.group(1)[0], 'v': f(v.group(2))}
    return out


def y2022():
    out, pend = {}, ''
    for line in layout(PDF('notas_corte_2022.pdf')).splitlines():
        m = re.match(r'\s*(?:[A-Za-zñ]+\s+)?(\d{4})([pvi]?)\s+(.*?)\s{2,}' + NUM + r'(E?)\s*$', line)
        if not m:
            # izen luzeak: lehen lerroa kodearen aurretik
            t = line.strip()
            pend = t if t.startswith(('Grao', 'PCEO', 'Simult', 'Sim.', 'Programa', 'PARS')) else ''
            continue
        code, suf, name, v, e = m.groups()
        code = code + {'': '0', 'p': '0', 'v': '1', 'i': '1'}[suf]
        name = re.sub(r'\s*\((\*+|pechada[^)]*)\)\s*', ' ', (pend + ' ' + name).strip())
        name = re.sub(r'\s*\(pechada.*$', '', re.sub(r'\s*\(\*\)', '', name)).strip()
        out[code] = {'n': name, 'kind': 'E' if e else 'O', 'v': f(v)}
        pend = ''
    return out


def main():
    E = {'2022': y2022()}
    E.update(three_years())
    E['2026'] = y2026()
    for y in sorted(E):
        print(y, len(E[y]), 'gradu')
    json.dump(E, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
