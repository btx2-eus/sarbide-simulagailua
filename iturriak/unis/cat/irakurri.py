"""Generalitateko preinscripcio-agiriak (PDF, testu-geruzarekin) irakurtzen ditu `pdftotext -bbox`-ekin.
Erabilera: python3 irakurri.py  → plazak_2026.json, ebakiak_2021_2025.json, ebakiak_2026.json, plazak_2025.json

Errenkada bakoitza 5 digituko kode batek markatzen du (ezkerreko zutabean); izenaren lerro zatituak
y-posizio hurbilenaren kodeari esleitzen zaizkio (lerroak kodearen goian eta behean daude, zentratuta).
"""
import re, json, html, subprocess, os

HERE = os.path.dirname(os.path.abspath(__file__))
NUM = re.compile(r'\d{1,2},\d{3}')


def words(pdf):
    xml = subprocess.run(['pdftotext', '-bbox', os.path.join(HERE, pdf), '-'], capture_output=True, text=True).stdout
    for page in re.findall(r'<page.*?</page>', xml, re.S):
        yield [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
               re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page)]


def rows(pdf, code_x, ymax_gap=22):
    """→ [(code, [words of the row])]; code_x = max xMax of the code column."""
    out = []
    for ws in words(pdf):
        codes = [w for w in ws if w[2] <= code_x and re.fullmatch(r'\d{5}', w[4])]
        if not codes:
            continue
        cy = [((c[1] + c[3]) / 2, c) for c in codes]
        groups = {c[4] + '@' + str(c[1]): [] for c in codes}
        top = min(y for y, _ in cy) - ymax_gap
        head = [w for w in ws if w[4] == 'Codi' and w[3] < min(y for y, _ in cy)]
        if head:  # taularen goiburua: haren azpitik bakarrik
            top = max(top, max(w[3] for w in head) + 1)
        hdr = [w for w in ws if w[4] in ('Observacions', 'Població', 'Universitat') and w[3] < min(y for y, _ in cy)]
        if hdr:
            top = max(top, max(w[3] for w in hdr) + 1)
        for w in ws:
            if w in codes:
                continue
            wy = (w[1] + w[3]) / 2
            if wy < top:
                continue  # page header
            y, c = min(cy, key=lambda t: abs(t[0] - wy))
            if abs(y - wy) <= ymax_gap:
                groups[c[4] + '@' + str(c[1])].append(w)
        for c in codes:
            out.append((c[4], groups[c[4] + '@' + str(c[1])]))
    return out


def text(ws, x0, x1):
    sel = [w for w in ws if x0 <= w[0] < x1]
    sel.sort(key=lambda w: (round((w[1] + w[3]) / 2 / 4), w[0]))
    return ' '.join(w[4] for w in sel)


def num(s):
    return float(s.replace(',', '.'))


def places_2026():
    out = {}
    for code, ws in rows('Preins-2026-Juny_v4.pdf', 105):
        p = text(ws, 685, 725)
        out[code] = {'name': text(ws, 105, 424), 'uni': text(ws, 424, 478), 'pob': text(ws, 478, 605),
                     'tipus': text(ws, 605, 685), 'p': int(p) if p.isdigit() else None,
                     'preu': text(ws, 725, 820), 'obs': text(ws, 820, 2000)}
    return out


def cuts_5y():
    # Juny 2021…2025, (inici, final) per urte; zutabeen x-erdiguneak goiburutik
    cols = {}
    for i, y in enumerate(range(2021, 2026)):
        cols[(y, 'i')] = 700 + i * 136
        cols[(y, 'f')] = 768 + i * 136
    out = {}
    for code, ws in rows('Notes-de-tall-via-PAU-CFGS_2021_2025.pdf', 92):
        d = {'name': text(ws, 92, 445), 'pob': text(ws, 445, 610), 'uni': text(ws, 610, 680)}
        odd = [w[4] for w in ws if w[0] >= 680 and not NUM.fullmatch(w[4])]
        if odd:
            d['odd'] = odd
        for w in ws:
            if w[0] >= 680 and NUM.fullmatch(w[4]):
                xc = (w[0] + w[2]) / 2
                k = min(cols, key=lambda k: abs(cols[k] - xc))
                assert abs(cols[k] - xc) < 25, (code, w)
                d[f'{k[0]}{k[1]}'] = num(w[4])
        out[code] = d
    return out


def cuts_2026():
    out = {}
    for code, ws in rows('Notes-tall-7a-assignacio_juny_2026.pdf', 70):
        v = [w for w in ws if 378 <= w[0] < 415 and NUM.fullmatch(w[4])]
        out[code] = {'name': text(ws, 70, 335), 'uni': text(ws, 335, 378), 'c': num(v[0][4]) if v else None,
                     'odd': [w[4] for w in ws if 378 <= w[0] < 415 and not NUM.fullmatch(w[4])]}
    return out


def places_2025():
    out = {}
    for code, ws in rows('quadre_comparatiu_nota_tall_juny_2025.pdf', 90):
        p = text(ws, 610, 660)
        out[code] = {'name': text(ws, 90, 395), 'pob': text(ws, 395, 555), 'uni': text(ws, 555, 610),
                     'p': int(p) if p.isdigit() else None}
    return out


if __name__ == '__main__':
    for fn, f in (('plazak_2026.json', places_2026), ('ebakiak_2021_2025.json', cuts_5y),
                  ('ebakiak_2026.json', cuts_2026), ('plazak_2025.json', places_2025)):
        d = f()
        json.dump(d, open(os.path.join(HERE, fn), 'w'), ensure_ascii=False, indent=0)
        print(fn, len(d))
