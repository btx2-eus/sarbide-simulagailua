#!/usr/bin/env python3
"""UEx: "Tabla de Ponderaciones de Materias de la PAU en Titulaciones de GRADO · Aplicable para la Admisión de los
Cursos 2026-27 y 2027-28" (Gobernu Kontseilua 2026-05-21, ziurtagiria) → haztapenak.json.

Erabilera: python3 haztapenak.py

Iturria: pdf/ponderaciones_2026-28.pdf; 1. orria ziurtagiria, 2. eta 3. orriak taula (orri etzanak): ezkerrean gradu-izena,
gainean ikasgai-zutabeak goiburu biratuekin, balioak `0,1` / `0,2`.
Hizkuntzak: "L. Extr. - Inglés / Francés / Portugués" → Inglés = `ingelesa` (fase komuneko ingelesa), Francés = `atzerri2`
(Kantabriako paketearen irizpidea); portugesa ez da erabiltzen (bat ez badator, `langs`-en).
Ikasgai komunak ere haztatzen dira (Historia de España, Historia de la Filosofía, Lengua Castellana).
OHARRA: lehenik pdftocairo-rekin berridazten da (Galizia/UCLM PDFetan bezala, -bbox seguru egiteko).
"""
import html, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'ponderaciones_2026-28.pdf')
RULES = [
    ('Dibujo Técnico AAPD', 'marrazketa_teknikoa_ap'), ('Dibujo Técnico', 'marrazketa_teknikoa'),
    ('Dibujo Artístico', 'marrazketa_artistikoa'), ('Técnicas Expr.', 'teknika_grafikoak'),
    ('Matem. Aplic.', 'mate_gz'), ('Matemáticas', 'matematika'), ('Biología', 'biologia'), ('Física', 'fisika'),
    ('Química', 'kimika'), ('Geología', 'geologia'), ('Tecnología', 'teknologia'), ('Latín', 'latina'),
    ('Empresa', 'enpresa'), ('Geografía', 'geografia'), ('Griego', 'greziera'), ('Historia Arte', 'artearen_historia'),
    ('Ciencias Generales', 'zientzia_orokorrak'), ('Movimientos', 'mugimenduak'), ('Diseño', 'diseinua'),
    ('Fundamentos', 'oinarri_artistikoak'), ('Escénicas', 'arte_eszenikoak'), ('Análisis Musical', 'musika_analisia'),
    ('Coro', 'korua'), ('Literatura Dramática', 'literatura_dramatikoa'), ('Música Danza', 'musika_historia'),
    ('Historia España', 'espainiako_historia'), ('Hist. Filosofía', 'filosofiaren_historia'), ('Lengua Cast.', 'gaztelania'),
    ('Inglés', 'LE_en'), ('Francés', 'LE_fr'), ('Portugués', 'LE_pt'),
]


def subject(name):
    for k, sid in RULES:
        if all(x in name for x in k.split()):
            return sid
    sys.exit(f'zutabe ezezaguna: {name!r}')


def page(pdf, p):
    out = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    return [dict(x0=float(a), y0=float(b), x1=float(c), y1=float(d), t=html.unescape(t))
            for a, b, c, d, t in re.findall(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">([^<]*)</word>', out)]


def main():
    tmp = os.path.join(tempfile.mkdtemp(), 'p.pdf')
    subprocess.run(['pdftocairo', '-pdf', PDF, tmp], check=True)
    res, nval = [], 0
    for p in (2, 3):
        W = page(tmp, p)
        V = [w for w in W if re.fullmatch(r'0[,.]\d', w['t'])]
        ytop, xleft = min(w['y0'] for w in V), min(w['x0'] for w in V)
        H = [w for w in W if 50 < w['y0'] and w['y1'] < ytop + 1 and w['x0'] > xleft - 10 and w['y1'] - w['y0'] > (w['x1'] - w['x0'])]
        cols = []
        for w in sorted(H, key=lambda w: w['x0']):
            if cols and w['x0'] - cols[-1][0] < 4:
                cols[-1][1].append(w)
            else:
                cols.append([w['x0'], [w]])
        C = [((ws[0]['x0'] + ws[0]['x1']) / 2, subject(' '.join(w['t'] for w in sorted(ws, key=lambda w: -w['y0'])))) for x, ws in cols]
        rows = {}
        for w in W:
            if w['y0'] > ytop - 3 and w['x1'] < xleft - 2 and w['y0'] < 500:
                rows.setdefault(round(w['y0']), []).append(w)
        R = [{'y': y, 'name': ' '.join(w['t'] for w in sorted(ws, key=lambda w: w['x0'])), 'raw': {}} for y, ws in sorted(rows.items())]
        for v in V:
            r = min(R, key=lambda r: abs(r['y'] - v['y0']))
            cx = (v['x0'] + v['x1']) / 2
            x, sid = min(C, key=lambda c: abs(c[0] - cx))
            assert abs(r['y'] - v['y0']) < 3 and abs(x - cx) < 6, (v, r['name'])
            assert sid not in r['raw'], (r['name'], sid)
            r['raw'][sid] = float(v['t'].replace(',', '.'))
            nval += 1
        print(f'{p}. orria: {len(C)} zutabe, {len(R)} errenkada')
        for r in R:
            raw = r['raw']
            w = {k: v for k, v in raw.items() if not k.startswith('LE_')}
            l = {k: raw.get('LE_' + k, 0) for k in ('en', 'fr', 'pt')}
            if l['en']:
                w['ingelesa'] = l['en']
            if l['fr']:
                w['atzerri2'] = l['fr']
            langs = l if l['pt'] != l['fr'] else None
            res.append({'name': r['name'], 'w': w, 'langs': langs})
    json.dump(res, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(res), 'errenkada;', nval, 'zenbaki')
    for r in res:
        print(f"  {r['name'][:60]:60} {len(r['w']):2} {r['langs'] or ''}")


if __name__ == '__main__':
    main()
