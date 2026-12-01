"""Madrilgo barruti bakarreko (DUM) ebaki-noten PDFak irakurtzen ditu (testu-geruza, pdftotext -bbox).
Erabilera: python3 ebakiak.py URTEA PDF  → JSON lerroak stdout-era: kodea, unibertsitatea, atala, izena, Grupo 1 ohikoa.
"""
import re, sys, json, html, subprocess, unicodedata

UNI = {'COMPLUTENSE': 'UCM', 'AUTÓNOMA': 'UAM', 'ALCALÁ': 'UAH', 'CARLOS': 'UC3M', 'POLITÉCNICA': 'UPM', 'REY': 'URJC'}
RAMAS = {'Artes y Humanidades': 1, 'Ciencias': 2, 'Ciencias de la Salud': 3, 'Ciencias Sociales y Jurídicas': 4,
         'Ingeniería y Arquitectura': 5}
OTHER = ('Dobles Grados', 'Grados conjuntos', 'Grados Conjuntos', 'Grados Interuniversitarios', 'Dobles Titulaciones',
         'Doble Grado', 'Dobles grados', 'Grados Interuniversitarios Conjuntos')


def words(pdf):
    xml = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    for page in re.findall(r'<page.*?</page>', xml, re.S):
        yield [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
               re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page)]


def lines(ws, tol=2.5):
    out = []
    for w in sorted(ws, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1]['y'] - yc) < tol:
            out[-1]['w'].append(w)
        else:
            out.append({'y': yc, 'w': [w]})
    for l in out:
        l['w'].sort()
        l['t'] = ' '.join(w[4] for w in l['w'])
    return out


NUM = re.compile(r'^(\d{1,2},\d{2,3})(\*?)$')


def parse(pdf):
    uni, sec, adsc, centre = None, None, False, None
    rows = []
    for ws in words(pdf):
        L = lines(ws)
        # header geometry: 'Grupo 1' then first Ord/Ordinaria and Ext/Extraord under it
        g1 = next((w for i, w in enumerate(ws) if w[4] == 'Grupo' and i + 1 < len(ws) and ws[i + 1][4] == '1'), None)
        if not g1:
            continue
        hdr_y = g1[3]
        subs = sorted([w for w in ws if w[4].rstrip('.') in ('Ord', 'Ordinaria', 'Ext', 'Extr', 'Extraord') and hdr_y < w[1] < hdr_y + 20])
        ordw = min((w for w in subs if w[4].startswith('Ord')), key=lambda w: abs((w[0] + w[2]) / 2 - (g1[0] + g1[2]) / 2 - 0) if False else w[0])
        extw = next(w for w in subs if w[4].startswith('Ext') and w[0] > ordw[2])
        ox = (ordw[0] + ordw[2]) / 2
        codes = [w for w in ws if re.fullmatch(r'\d{4}', w[4]) and w[0] < ordw[0] - 100 and w[1] > hdr_y]
        code_x = max(c[2] for c in codes) if codes else 0
        # section lines (no code, centred, matching known headings) in page order
        events = []
        for l in L:
            t = l['t']
            if l['y'] <= hdr_y and 'UNIVERSIDAD' in t:
                for k, v in UNI.items():
                    if k in t:
                        if v != uni:
                            uni, sec, adsc, centre = v, None, False, None
            if t.upper() == 'CENTROS ADSCRITOS' and l['y'] <= hdr_y + 12:
                events.append((-1, t))
            if l['y'] > hdr_y + 12:
                if t in RAMAS or t in OTHER or t.upper() == 'CENTROS ADSCRITOS':
                    events.append((l['y'], t))
                elif not any(re.fullmatch(r'\d{4}', w[4]) for w in l['w']) and l['w'][0][0] > code_x + 60 \
                        and not any(NUM.match(w[4]) or w[4] in ('-----', '*') for w in l['w']) and len(t) < 70:
                    events.append((l['y'], 'CENTRE:' + t))
        name_ws = [w for w in ws if code_x < w[0] and w[2] < ordw[0] - 4 and w[1] > hdr_y + 10]
        ev = sorted(events)
        for c in sorted(codes, key=lambda c: c[1]):
            cy = (c[1] + c[3]) / 2
            while ev and ev[0][0] < cy:
                t = ev.pop(0)[1]
                if t.upper() == 'CENTROS ADSCRITOS':
                    adsc, sec = True, None
                elif t.startswith('CENTRE:'):
                    centre = t[7:]
                else:
                    sec = t
            # name: words nearest to this code (by y) among codes
            mine = []
            for w in name_ws:
                wy = (w[1] + w[3]) / 2
                near = min(codes, key=lambda k: abs((k[1] + k[3]) / 2 - wy))
                if near is c and abs(wy - cy) < 16 and not any(abs(e[0] - wy) < 2 for e in events):
                    mine.append(w)
            name = ' '.join(w[4] for w in sorted(mine, key=lambda w: (round((w[1] + w[3]) / 2), w[0])))
            vals = [w for w in ws if abs((w[1] + w[3]) / 2 - cy) < 3 and ordw[0] - 15 < w[0] and w[2] < extw[0] - 1]
            val, star = None, False
            for w in sorted(vals):
                m = NUM.match(w[4])
                if m and val is None:
                    val, star = float(m.group(1).replace(',', '.')), bool(m.group(2))
                elif w[4] == '*':
                    star = True
                elif w[4].startswith('---'):
                    val = 'none'
            rows.append({'code': c[4], 'uni': uni, 'sec': sec, 'adsc': adsc, 'centre': centre if adsc else None,
                         'name': name, 'c': val, 'star': star})
    return rows


if __name__ == '__main__':
    for r in parse(sys.argv[2]):
        print(json.dumps(r, ensure_ascii=False))
