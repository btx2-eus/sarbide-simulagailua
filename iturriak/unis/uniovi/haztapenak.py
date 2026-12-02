#!/usr/bin/env python3
"""Uniovi: "Parámetros de ponderación de materias para la admisión a enseñanzas oficiales de grado" (PAU) → haztapenak.json.

Erabilera: python3 haztapenak.py

Iturria: pdf/ponderaciones_pau.pdf (Díptico Ponderaciones PAU, DL AS 2720-2024; Gobernu Kontseiluaren erabakiak
2023-06-26, 2023-12-01 eta 2024-07-26). 2. orrian taula: gradu bat errenkadako, 38 ikasgai-zutabe goiburu biratuekin.
Zutabeen x-erdiguneak goiburuko lerro bertikaletatik (lerro bat edo bi zutabeko); balioak (`0,1`/`0,2`) zutabe
hurbilenari eta errenkada hurbilenari esleitzen zaizkio.
Atzerriko hizkuntzak: Uniovik 1. eta 2. atzerriko hizkuntza bereizten ditu, eta hizkuntza bakoitza bere zutabean.
1. hizkuntza: ingelesa = frantsesa = alemana bada → `atzerri1` (edozein lehen hizkuntza), bestela ingelesa → `ingelesa`
eta frantsesa/alemanaren txikiena → `atzerri1` (aplikazioak gakoen artean handiena hartzen du);
2. hizkuntza → `atzerri2` = frantsesa eta alemanaren txikiena (Euskadin 2. hizkuntza ia beti frantsesa edo alemana da).
Hizkuntzak ez badatoz bat, `langs`-en benetako balioak (sortu.py-k ohar bihurtzen ditu). Italiera eta portugesa ez.
"""
import html, json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'ponderaciones_pau.pdf')
RULES = [
    ('Musical', 'musika_analisia'), ('Escénicas', 'arte_eszenikoak'), ('Biología', 'biologia'),
    ('Generales', 'zientzia_orokorrak'), ('Vocal', 'korua'), ('Fundamentos', 'oinarri_artistikoak'),
    ('Movimientos', 'mugimenduak'), ('Dibujo Artístico', 'marrazketa_artistikoa'),
    ('Plásticas', 'marrazketa_teknikoa_ap'), ('Dibujo Técnico', 'marrazketa_teknikoa'),
    ('Negocio', 'enpresa'), ('Diseño', 'diseinua'), ('Física', 'fisika'), ('Geografía', 'geografia'),
    ('Geología', 'geologia'), ('Griego', 'greziera'), ('España', 'espainiako_historia'),
    ('Filosofía', 'filosofiaren_historia'), ('Música', 'musika_historia'), ('Arte', 'artearen_historia'),
    ('Latín', 'latina'), ('Castellana', 'gaztelania'), ('Dramática', 'literatura_dramatikoa'),
    ('Sociales', 'mate_gz'), ('Matemáticas', 'matematika'), ('Química', 'kimika'), ('Gráfico', 'teknika_grafikoak'),
    ('Tecnología', 'teknologia'),
]
LANGS = {'Inglés': 'en', 'Francés': 'fr', 'Alemán': 'de', 'Italiano': 'it', 'Portugués': 'pt'}


def subject(name):
    for k, sid in RULES:
        if (k.lower() in name.lower()) if ' ' in k else re.search(r'\b' + k + r'\b', name):
            return sid
    sys.exit(f'zutabe ezezaguna: {name!r}')


def words(page):
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), PDF, '-'], capture_output=True, text=True).stdout
    return [dict(x0=float(a), y0=float(b), x1=float(c), y1=float(d), t=html.unescape(t))
            for a, b, c, d, t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', out)]


def main():
    W = words(2)
    V = [w for w in W if w['t'] in ('0,1', '0,2')]
    ytop, xleft = min(v['y0'] for v in V), min(v['x0'] for v in V) - 6
    # goiburuko lerro bertikalak (hitz luzeak) → zutabeak; x0 hurbilak (< 10) zutabe bera
    H = sorted([w for w in W if w['y1'] < ytop - 2 and w['x0'] > xleft - 4 and w['y1'] - w['y0'] > (w['x1'] - w['x0']) * 0.9],
               key=lambda w: w['x0'])
    lines = defaultdict(list)
    for w in H:
        lines[round(w['x0'])].append(w)
    L = [(x, ' '.join(w['t'] for w in sorted(ws, key=lambda w: -w['y0'])), (ws[0]['x0'] + ws[0]['x1']) / 2) for x, ws in sorted(lines.items())]
    cols = []
    for x, txt, cx in L:
        if cols and x - cols[-1]['x'] < 10:
            cols[-1]['name'] += ' ' + txt
            cols[-1]['cx'] = (cols[-1]['cx'] + cx) / 2
        else:
            cols.append({'x': x, 'name': txt, 'cx': cx})
    # 1.ª / 2.ª atzerriko hizkuntza: lehen "Lengua Extranjera" multzoa = 1.a, bigarrena = 2.a
    seen = set()
    for c in cols:
        m = re.search(r'Lengua Extranjera:?\s*(\w+)', c['name'])
        if m and m.group(1) in LANGS:
            ln = LANGS[m.group(1)]
            c['id'] = ('LE2_' if ln in seen else 'LE1_') + ln
            seen.add(ln)
        elif 'Lengua Extranjera' in c['name']:   # "Lengua Extranjera:" + "Portugués" lerro banatan
            c['id'] = 'LE2_pt'
        else:
            c['id'] = subject(c['name'])
    print(len(cols), 'zutabe:', ', '.join(c['id'] for c in cols))
    # errenkadak: izenen lerroak (zutabe-zenbakien ezkerrean, adar-etiketen eskuinean)
    names = [w for w in W if w['y0'] >= ytop - 3 and 215 < w['x0'] and w['x1'] < xleft and w['y1'] - w['y0'] < 12]
    rows = defaultdict(list)
    for w in names:
        rows[round(w['y0'] * 2) / 2].append(w)
    # errenkadaren erdigunea (izenak 9,5 altu, balioak 7 altu)
    R = sorted((y + (ws[0]['y1'] - ws[0]['y0']) / 2, ' '.join(w['t'] for w in sorted(ws, key=lambda w: w['x0']))) for y, ws in rows.items())
    out = [{'name': re.sub(r'\s+', ' ', n).strip(), 'y': y, 'raw': {}} for y, n in R]
    for v in V:
        vy = (v['y0'] + v['y1']) / 2
        r = min(out, key=lambda r: abs(r['y'] - vy))
        c = min(cols, key=lambda c: abs(c['cx'] - (v['x0'] + v['x1']) / 2))
        assert abs(r['y'] - vy) < 3 and abs(c['cx'] - (v['x0'] + v['x1']) / 2) < 6, (v, r['name'], c['name'])
        assert c['id'] not in r['raw'], (r['name'], c['id'])
        r['raw'][c['id']] = float(v['t'].replace(',', '.'))
    res, diffs = [], []
    for r in out:
        raw, w = r['raw'], {}
        for k, x in raw.items():
            if not k.startswith('LE'):
                w[k] = x
        # hizkuntzak (ikus goiko azalpena): berdinak badira, gako bakarra; bestela ingelesa / frantsesa-alemanaren txikiena
        l1 = {k[4:]: raw.get(k, 0) for k in ('LE1_en', 'LE1_fr', 'LE1_de')}
        l2 = {k[4:]: raw.get(k, 0) for k in ('LE2_en', 'LE2_fr', 'LE2_de')}
        if any(l1.values()):
            if len(set(l1.values())) == 1:
                w['atzerri1'] = l1['en']
            else:
                diffs.append(f"1.a hizkuntza ez berdina: {r['name']} {l1}")
                if l1['en']:
                    w['ingelesa'] = l1['en']
                o = min(l1['fr'], l1['de'])
                if o and o <= l1['en']:
                    w['atzerri1'] = o
                elif o:
                    sys.exit(f"frantsesa/alemana > ingelesa: {r['name']}")
        if any(l2.values()):
            if len(set(l2.values())) != 1:
                diffs.append(f"2.a hizkuntza ez berdina: {r['name']} {l2}")
            o = min(l2['fr'], l2['de'])
            if o:
                w['atzerri2'] = o
        langs = {'1': l1, '2': l2} if len(set(l1.values())) > 1 or len(set(l2.values())) > 1 else None
        it = {k: raw[k] for k in raw if k.endswith(('_it', '_pt'))}
        if r['raw']:
            res.append({'name': r['name'], 'w': w, 'langs': langs, 'it_pt': it})
    for d in diffs:
        print('  !', d)
    json.dump(res, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(res), 'errenkada,', sum(len(r['w']) for r in res), 'balio (', len(V), 'zenbaki PDFan )')
    for r in res:
        print(f"  {r['name'][:70]:70} {len(r['w'])}")


if __name__ == '__main__':
    main()
