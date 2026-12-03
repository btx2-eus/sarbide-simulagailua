#!/usr/bin/env python3
"""UCLM: "Parámetros de ponderación para estudiantes que superen la PAU · Admisión a estudios de Grado.
Curso 2027/28 y curso 2028/29" (Secretaría General, 2026-07-02) → haztapenak.json.

Erabilera: python3 haztapenak.py

Iturria: pdf/ponderaciones_2027-28.pdf, orri bakarra (Excel). Errenkada bat gradu-izeneko; ezkerrean "X" bat gradua
ematen duen campus bakoitzeko (Albacete, Ciudad Real, Cuenca, Toledo, Almadén, Talavera de la Reina); gero adarra eta
izena; eskuinean ikasgai-zutabeak goiburu biratuekin. Balioak `0,1` / `0,2` (behin `0.2`).
Hizkuntzak: "Segunda Lengua Extranjera II: Inglés / Francés / Alemán / Italiano" zutabe bananduak → `atzerri2` =
frantsesa eta alemanaren txikiena (Uniovi paketearen irizpide bera); hizkuntzak bat ez badatoz, `langs`-en balioak.
Ikasgai komunek (Historia de España, Filosofía, Lengua castellana) ez dute baliorik taulan.
OHARRA: PDFaren metadatuek pdftotext -bbox hausten dute → lehenik pdftocairo-rekin berridazten da (aldi baterako).
"""
import html, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'ponderaciones_2027-28.pdf')
CAMPUS = [('Albacete', 120), ('Ciudad Real', 179), ('Cuenca', 238), ('Toledo', 297), ('Almadén', 356), ('Talavera de la Reina', 416)]
RULES = [
    ('Dibujo técnico aplicados', 'marrazketa_teknikoa_ap'), ('Dibujo técnico', 'marrazketa_teknikoa'),
    ('Dibujo artístico', 'marrazketa_artistikoa'), ('Técnicas expresión', 'teknika_grafikoak'),
    ('Matemáticas aplicadas', 'mate_gz'), ('Matemáticas', 'matematika'), ('Biología', 'biologia'), ('Física', 'fisika'),
    ('Química', 'kimika'), ('Geología', 'geologia'), ('Tecnología', 'teknologia'), ('Latín', 'latina'),
    ('Empresa', 'enpresa'), ('Geografía', 'geografia'), ('Griego', 'greziera'), ('Historia Arte', 'artearen_historia'),
    ('Ciencias Generales', 'zientzia_orokorrak'), ('Movimientos', 'mugimenduak'), ('Diseño', 'diseinua'),
    ('Fundamentos', 'oinarri_artistikoak'), ('Escénicas', 'arte_eszenikoak'), ('Análisis musical', 'musika_analisia'),
    ('Coro', 'korua'), ('Literatura dramática', 'literatura_dramatikoa'), ('Danza', 'musika_historia'),
    ('Historia España', 'espainiako_historia'), ('Historia Filosofía', 'filosofiaren_historia'), ('castellana', 'gaztelania'),
]
LANGS = {'Inglés': 'en', 'Francés': 'fr', 'Alemán': 'de', 'Italiano': 'it', 'Portugués': 'pt'}


def subject(name):
    m = re.search(r'Extranjera.*?(Inglés|Francés|Alemán|Italiano|Portugués)', name)
    if m:
        return 'LE2_' + LANGS[m.group(1)]
    for k, sid in RULES:
        if all(x in name for x in k.split()):
            return sid
    sys.exit(f'zutabe ezezaguna: {name!r}')


def main():
    tmp = os.path.join(tempfile.mkdtemp(), 'p.pdf')
    subprocess.run(['pdftocairo', '-pdf', PDF, tmp], check=True)
    out = subprocess.run(['pdftotext', '-bbox', tmp, '-'], capture_output=True, text=True).stdout
    W = [dict(x0=float(a), y0=float(b), x1=float(c), y1=float(d), t=html.unescape(t))
         for a, b, c, d, t in re.findall(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">([^<]*)</word>', out)]
    V = [w for w in W if re.fullmatch(r'0[,.]\d', w['t'])]
    ytop, xleft = min(w['y0'] for w in V), min(w['x0'] for w in V)
    # zutabeak: goiburuko hitz biratuak, x0 berdinekoak multzo bat
    H = [w for w in W if 150 < w['y0'] and w['y1'] < ytop - 2 and w['x0'] > xleft - 10 and w['y1'] - w['y0'] > (w['x1'] - w['x0'])]
    cols = []
    for w in sorted(H, key=lambda w: w['x0']):
        if cols and w['x0'] - cols[-1][0] < 5:
            cols[-1][1].append(w)
        else:
            cols.append([w['x0'], [w]])
    C = sorted(((x + 5.5, subject(' '.join(w['t'] for w in sorted(ws, key=lambda w: -w['y0'])))) for x, ws in cols))
    # errenkadak: izenak x >= 560 (adar-etiketak ezkerrago)
    rows = {}
    for w in W:
        if w['y0'] > ytop - 3 and 560 < w['x0'] and w['x1'] < xleft - 2:
            rows.setdefault(round(w['y0']), []).append(w)
    R = [{'y': y, 'name': ' '.join(w['t'] for w in sorted(ws, key=lambda w: w['x0'])).replace(' \xad ', ' - ').replace('\xad', '-'),
          'campus': [], 'raw': {}} for y, ws in sorted(rows.items())]
    for w in W:
        if w['t'] == 'X' and w['y0'] > ytop - 3 and w['x1'] < 440:
            r = min(R, key=lambda r: abs(r['y'] - w['y0']))
            c = min(CAMPUS, key=lambda c: abs(c[1] - w['x0']))
            assert abs(r['y'] - w['y0']) < 3 and abs(c[1] - w['x0']) < 8, w
            r['campus'].append(c[0])
    for v in V:
        r = min(R, key=lambda r: abs(r['y'] - v['y0']))
        cx = (v['x0'] + v['x1']) / 2
        x, sid = min(C, key=lambda c: abs(c[0] - cx))
        assert abs(r['y'] - v['y0']) < 3 and abs(x - cx) < 8, (v, r['name'])
        assert sid not in r['raw'], (r['name'], sid)
        r['raw'][sid] = float(v['t'].replace(',', '.'))
    res, diffs = [], []
    for r in R:
        assert r['campus'], r['name']
        raw = r['raw']
        w = {k: v for k, v in raw.items() if not k.startswith('LE2_')}
        l2 = {k: raw.get('LE2_' + k, 0) for k in ('en', 'fr', 'de', 'it')}
        o = min(l2['fr'], l2['de'])
        if o:
            w['atzerri2'] = o
        langs = l2 if len(set(l2.values())) > 1 else None
        if langs:
            diffs.append(f"{r['name']}: {l2}")
        res.append({'name': re.sub(r'\s+', ' ', r['name']).strip(), 'campus': r['campus'], 'w': w, 'langs': langs})
    json.dump(res, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(C), 'zutabe;', len(res), 'errenkada;', len(V), 'zenbaki')
    for d in diffs:
        print('  hizkuntzak:', d)
    for r in res:
        print(f"  {r['name'][:62]:62} {','.join(c[:3] for c in r['campus']):24} {len(r['w'])}")


if __name__ == '__main__':
    main()
