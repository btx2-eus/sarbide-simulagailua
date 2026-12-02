#!/usr/bin/env python3
"""CiUG: "Parámetros de ponderación ... do Sistema Universitario de Galicia · Acceso ao curso 2027-2028" → haztapenak.json.

Erabilera: python3 haztapenak.py

Iturria: pdf/ponderacions_2027.pdf (CiUG, 2026-10-13, "ponderacions_2027_v1"). 6 orri, taula bat orriko
(Artes e Humanidades, Ciencias, Ciencias da Saúde, Enxeñaría e Arquitectura, Ciencias Sociais e Xurídicas,
Dobres graos abertos); orri bakoitzak bere zutabeak ditu (goiburu biratuak). Gelaxka guztiek balio bat dute (0 barne).
Haztapenak gradu-izen orokorrari lotuta daude (ez campusari): hiru unibertsitateentzat berdinak.
Hizkuntza: "2ª Lingua estranxeira II" bakarrik haztatzen da → `atzerri2` (1. atzerriko hizkuntza ikasgai komuna da).
OHARRA: PDFaren "Author" metadatuak pdftotext -bbox hausten du → lehenik pdftocairo-rekin berridazten da (aldi baterako).
"""
import html, json, os, re, subprocess, sys, tempfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'ponderacions_2027.pdf')
RULES = [   # (goiburuko hitzak, gure ikasgai-id), ordena garrantzitsua (zehatzena lehenik)
    ('Debuxo técnico aplicado', 'marrazketa_teknikoa_ap'), ('Debuxo técnico', 'marrazketa_teknikoa'),
    ('Debuxo artístico', 'marrazketa_artistikoa'), ('Técnicas expresión', 'teknika_grafikoak'),
    ('Artes escénicas', 'arte_eszenikoak'), ('Matemáticas aplicadas', 'mate_gz'), ('Matemáticas', 'matematika'),
    ('Bioloxía', 'biologia'), ('Deseño', 'diseinua'), ('Empres', 'enpresa'), ('Física', 'fisika'),
    ('Fundamentos artísticos', 'oinarri_artistikoak'), ('Grego', 'greziera'), ('Historia arte', 'artearen_historia'),
    ('Historia música', 'musika_historia'), ('Latín', 'latina'), ('Química', 'kimika'), ('Xeografía', 'geografia'),
    ('Xeoloxía', 'geologia'), ('ingua estranxeira', 'atzerri2'), ('Ciencias xerais', 'zientzia_orokorrak'),
    ('Tecnoloxía', 'teknologia'), ('Coro', 'korua'), ('Análise musical', 'musika_analisia'),
    ('Literatura dramática', 'literatura_dramatikoa'), ('ovementos culturais', 'mugimenduak'),
]

RAMA = {'CIENCIAS', 'DA', 'SAÚDE', 'SOCIAIS', 'E', 'XURÍDICAS', 'ENXEÑARÍA', 'ARQUITECTURA', 'ARTES', 'HUMANIDADES'}


def subject(name):
    words = set(name.split())
    for k, sid in RULES:
        if all(any(w.startswith(x) or w.endswith(x) for w in words) for x in k.split()):
            return sid
    sys.exit(f'zutabe ezezaguna: {name!r}')


def words(pdf, page):
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True, text=True).stdout
    return [dict(x0=float(a), y0=float(b), x1=float(c), y1=float(d), t=html.unescape(t))
            for a, b, c, d, t in re.findall(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">([^<]*)</word>', out)]


def main():
    tmp = os.path.join(tempfile.mkdtemp(), 'p.pdf')
    subprocess.run(['pdftocairo', '-pdf', PDF, tmp], check=True)
    res, total = [], 0
    for page in range(1, 7):
        W = words(tmp, page)
        V = [w for w in W if re.fullmatch(r'0(,\d+)?|1', w['t'])]
        total += len(V)
        xs, cl = sorted(set(round((w['x0'] + w['x1']) / 2) for w in V)), []
        for x in xs:
            if cl and x - cl[-1][-1] < 5:
                cl[-1].append(x)
            else:
                cl.append([x])
        cx = [sum(c) / len(c) for c in cl]
        ytop, xleft = min(w['y0'] for w in V), min(w['x0'] for w in V)
        rot = [w for w in W if w['y1'] - w['y0'] > (w['x1'] - w['x0']) * 1.2 and w['y1'] < ytop]
        hd = defaultdict(list)
        for w in rot:
            c = min(range(len(cx)), key=lambda i: abs(cx[i] - (w['x0'] + w['x1']) / 2))
            if abs(cx[c] - (w['x0'] + w['x1']) / 2) < 12:
                hd[c].append(w)
        cols = [subject(' '.join(w['t'] for w in hd[i])) for i in range(len(cx))]
        assert len(set(cols)) == len(cols), cols
        # errenkadak: balioen y-a; izenak: balioen ezkerrean, adar-etiketaren (RAMA) eskuinean
        ry = sorted(set(round(w['y0']) for w in V))
        rows = [{'y': y, 'name': [], 'raw': {}} for y in ry]
        rama = [w for w in W if w['y0'] > ytop - 3 and w['x1'] < xleft and w['y1'] - w['y0'] > (w['x1'] - w['x0']) * 1.5 and len(w['t']) > 2]  # adar-etiketa biratua
        nx = max(w['x1'] for w in rama) + 4 if rama else 0
        for w in W:
            if w['y0'] > ytop - 6 and nx < w['x0'] and w['t'] not in ('RAMA', 'GRAO') and w['x1'] < xleft - 2 and w not in rama:
                r = min(rows, key=lambda r: abs(r['y'] - w['y0']))
                if abs(r['y'] - w['y0']) < 9:
                    r['name'].append(w)
        for v in V:
            r = min(rows, key=lambda r: abs(r['y'] - v['y0']))
            c = min(range(len(cx)), key=lambda i: abs(cx[i] - (v['x0'] + v['x1']) / 2))
            assert cols[c] not in r['raw'], (page, r['y'], cols[c])
            r['raw'][cols[c]] = float(v['t'].replace(',', '.'))
        for r in rows:
            name = ' '.join(w['t'] for w in sorted(r['name'], key=lambda w: (round(w['y0']), w['x0'])))
            assert len(r['raw']) == len(cols) and name, (page, name, len(r['raw']))
            name = ' '.join(x for x in name.split() if x not in RAMA)   # 2.-3. orrietako adar-etiketa horizontalak
            res.append({'name': name, 'page': page,
                        'w': {k: v for k, v in r['raw'].items() if v}})
        print(f'{page}. orria: {len(cols)} zutabe, {len(rows)} errenkada')
    json.dump(res, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(res), 'errenkada,', total, 'zenbaki PDFan')
    for r in res:
        print(f"  {r['page']} {r['name'][:80]:80} {len(r['w'])}")


if __name__ == '__main__':
    main()
