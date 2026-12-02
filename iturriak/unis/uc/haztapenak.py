#!/usr/bin/env python3
"""Kantabriako Unibertsitateko haztapenak ("Estudios de Grado y Ponderaciones 2026-27", 2026/27tik aurrera).

Erabilera: python3 haztapenak.py → haztapenak_2627.json [{"name", "w": {ikasgaia: 0.2}}]

Taula ez da laukitxo-sarea: gradu bakoitzak bi buletzerrenda ditu (0,2 eta 0,1). Graduen arteko mugak taulako
marra horizontalak dira: orria 72 dpi-tan errendatzen da (pdftoppm, gris-eskala) eta ilun dauden lerro isolatuak
bilatzen dira. Zerrenden zutabeak buletaren x-aren arabera (≈288 → 0,2; ≈422 → 0,1); izena 140-280 tartean.
Hizkuntzak: UCk hizkuntza bakoitza bereiz haztatzen du, eta Inglés ez dator beti Alemán/Francés-ekin bat (adib. Historia:
alemana eta frantsesa 0,2, ingelesa ezer ez). Euskal ikasleentzat: Inglés → `ingelesa` (fase komuneko ingelesa);
Alemán = Francés (scriptak egiaztatzen du) → `atzerri2` (bigarren atzerriko hizkuntza onarpen-fasean). Italiano → kanpo.
"""
import html, json, os, re, subprocess, sys, tempfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf', 'pond_2026-27.pdf')
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
SUBJ = {
    'Alemán': 'x_alemana', 'Francés': 'x_frantsesa', 'Inglés': 'ingelesa', 'Italiano': 'x_italiera',
    'Análisis Musical II': 'musika_analisia', 'Artes Escénicas II': 'arte_eszenikoak', 'Biología': 'biologia',
    'Ciencias Generales': 'zientzia_orokorrak', 'Coro y Técnica Vocal II': 'korua',
    'Dibujo Artístico II': 'marrazketa_artistikoa', 'Dibujo Técnico II': 'marrazketa_teknikoa',
    'Dibujo Técnico Aplicado a las Artes Plásticas y al Diseño II': 'marrazketa_teknikoa_ap', 'Diseño': 'diseinua',
    'Empresa y Diseño de Modelos de Negocio': 'enpresa', 'Física': 'fisika', 'Fundamentos Artísticos': 'oinarri_artistikoak',
    'Geografía': 'geografia', 'Geología y Ciencias Ambientales': 'geologia', 'Griego II': 'greziera',
    'Historia de España': 'espainiako_historia', 'Historia de la Filosofía': 'filosofiaren_historia',
    'Historia de la Música y de la Danza': 'musika_historia', 'Historia del Arte': 'artearen_historia',
    'Latín II': 'latina', 'Lengua Castellana y Literatura II': 'gaztelania', 'Literatura Dramática': 'literatura_dramatikoa',
    'Matemáticas Aplicadas a las CCSS II': 'mate_gz', 'Matemáticas II': 'matematika',
    'Movimientos Culturales y Artísticos': 'mugimenduak', 'Química': 'kimika',
    'Técnicas de Expresión Gráfico-Plástica': 'teknika_grafikoak', 'Tecnología e Ingeniería II': 'teknologia',
}


def norm(s):
    return re.sub(r'[\s-]+', ' ', s).strip().lower()


LOW = {norm(k): v for k, v in SUBJ.items()}


def rules(page, tmp):
    """Marra horizontalen y-ak (pt) orri batean: goiburu-bandaren amaiera + lerro isolatuak."""
    base = os.path.join(tmp, f'p{page}')
    subprocess.run(['pdftoppm', '-r', '72', '-gray', '-f', str(page), '-l', str(page), PDF, base], check=True)
    f = [x for x in os.listdir(tmp) if x.startswith(f'p{page}') and x.endswith('.pgm')][0]
    d = open(os.path.join(tmp, f), 'rb').read()
    _, wh, _, px = d.split(b'\n', 3)
    w, h = map(int, wh.split())
    dark = [y for y in range(h) if sum(1 for x in range(140, 560) if px[y * w + x] < 160) > 300]
    runs = []
    for y in dark:
        if runs and y - runs[-1][-1] <= 3:
            runs[-1].append(y)
        else:
            runs.append([y])
    head = [r for r in runs if len(r) > 5]
    top = head[-1][-1] if head else 0
    return top, [r[0] for r in runs if len(r) <= 2 and r[0] > top]


def lines(ws):
    out = defaultdict(list)
    for w in ws:
        out[round(w[1])].append(w)
    L = []
    for y in sorted(out):
        if L and y - L[-1][0] < 3:
            L[-1][1].extend(out[y])
        else:
            L.append([y, list(out[y])])
    return [(y, ' '.join(w[4] for w in sorted(ws_, key=lambda w: w[0]))) for y, ws_ in L]


def main():
    xml = subprocess.run(['pdftotext', '-bbox', PDF, '-'], capture_output=True, text=True, check=True).stdout
    blocks = []   # [{'name': [...], 0.2: [...], 0.1: [...]}]
    with tempfile.TemporaryDirectory() as tmp:
        for pg, chunk in enumerate(xml.split('<page ')[1:], 1):
            W = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(chunk)]
            if not any(w[4] == '•' for w in W):
                continue
            top, R = rules(pg, tmp)
            bounds = [top] + R + [10_000]
            body = [w for w in W if (w[1] + w[3]) / 2 > top and w[0] > 140]
            bx = sorted({round(w[0]) for w in body if w[4] == '•'})
            c1 = [x for x in bx if x < bx[0] + 30]
            c2 = [x for x in bx if x >= bx[0] + 30]
            if not c2 or max(c2) - min(c2) > 30:
                sys.exit(f'orria {pg}: buleten x-ak {bx}')
            x1, x2 = min(c1) - 3, min(c2) - 3
            for i in range(len(bounds) - 1):
                B = [w for w in body if bounds[i] <= (w[1] + w[3]) / 2 - 2 < bounds[i + 1]]
                if not B:
                    continue
                name = ' '.join(t for _, t in lines([w for w in B if w[0] < x1]))
                cols = {}
                for key, lo, hi in ((0.2, x1, x2), (0.1, x2, 600)):
                    items = []
                    for _, t in lines([w for w in B if lo <= w[0] < hi]):
                        if t.startswith('•'):
                            items.append(t[1:].strip())
                        elif items:
                            items[-1] += ' ' + t
                        else:
                            sys.exit(f'orria {pg}: bulet gabeko lerroa {t!r}')
                    cols[key] = [re.sub(r'\s+', ' ', x) for x in items]
                if not name.strip():   # aurreko orriko gradu baten jarraipena
                    if not blocks:
                        sys.exit('lehen blokea izenik gabe')
                    for k in (0.2, 0.1):
                        blocks[-1][k] += cols[k]
                    continue
                blocks.append({'name': name, **cols})
    out, lang = [], []
    for b in blocks:
        name = re.sub(r'\s+', ' ', b['name']).strip()
        w = {}
        for k in (0.2, 0.1):
            for s in b[k]:
                sid = LOW.get(norm(s))
                if not sid:
                    sys.exit(f'{name}: ikasgai ezezaguna {s!r}')
                if sid in w:
                    sys.exit(f'{name}: {s} bi aldiz')
                w[sid] = k
        x = {k: w.pop(k) for k in list(w) if k.startswith('x_')}
        if x.get('x_alemana') != x.get('x_frantsesa'):
            sys.exit(f'{name}: alemana ≠ frantsesa {x}')
        if x.get('x_alemana'):
            w['atzerri2'] = x['x_alemana']
        if x.get('x_alemana') != w.get('ingelesa'):
            lang.append(f'{name}: ingelesa {w.get("ingelesa")}, alemana/frantsesa {x.get("x_alemana")}')
        out.append({'name': name, 'w': dict(sorted(w.items()))})
    json.dump(out, open(os.path.join(HERE, 'haztapenak_2627.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(out), 'gradu,', sum(len(r['w']) for r in out), 'balio')
    for l in lang:
        print('  ingelesa ≠ alemana/frantsesa:', l)


if __name__ == '__main__':
    main()
