#!/usr/bin/env python3
"""Gaztela eta Leongo lau unibertsitate publikoen haztapen-taulak, 2027-28 eta 2028-29 ikasturteak (BOCYL).

Erabilera: python3 haztapenak.py → haztapenak_2728.json {"uva": [{"name", "campus": [...], "w": {ikasgaia: 0.2}}], ...}

Lau taulek zutabe berdinak dituzte (33 ikasgai, goiburu biratuak). Zutabeen x-erdiguneak balioetatik hartzen dira
(`0,1` / `0,2`), eta izena goiburuko hitz bertikaletatik; goibururik gabeko orrietan (UVa 3-4) aurreko orrikoak.
Errenkadak: balio-lerroak; ezkerreko testua (zentroa, campusa, gradua) balio-lerro hurbilenari esleitzen zaio.
Atzerriko hizkuntza: ingelesa → `atzerri1` (scriptak egiaztatzen du alemana eta frantsesa berdinak direla);
italiera eta portugesa ez dira erabiltzen.
"""
import html, json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {'uva': 'uva_pond_2728.pdf', 'usal': 'usal_pond_2728.pdf', 'ule': 'ule_pond_2728.pdf', 'ubu': 'ubu_pond_2728.pdf'}
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
VAL = re.compile(r'^0,[12]$')
# goiburuko hitzak → ikasgaia (lehen bat datorren araua)
RULES = [
    ('Musical', 'musika_analisia'), ('Escénicas', 'arte_eszenikoak'), ('Biología', 'biologia'),
    ('Generales', 'zientzia_orokorrak'), ('Vocal', 'korua'), ('Fundamentos', 'oinarri_artistikoak'), ('Movimientos', 'mugimenduak'),
    ('Dibujo Artístico', 'marrazketa_artistikoa'),
    ('Plásticas', 'marrazketa_teknikoa_ap'), ('Dibujo técnico', 'marrazketa_teknikoa'),
    ('Negocio', 'enpresa'), ('Diseño', 'diseinua'), ('Física', 'fisika'), ('Fundamentos', 'oinarri_artistikoak'),
    ('Geografía', 'geografia'), ('Geología', 'geologia'), ('Griego', 'greziera'), ('España', 'espainiako_historia'),
    ('Filosofía', 'filosofiaren_historia'), ('Danza', 'musika_historia'), ('Arte', 'artearen_historia'),
    ('Latín', 'latina'), ('Castellana', 'gaztelania'), ('Alemán', 'x_alemana'), ('Francés', 'x_frantsesa'),
    ('Inglés', 'atzerri1'), ('Italiano', 'x_italiera'), ('Portugués', 'x_portugesa'),
    ('Dramática', 'literatura_dramatikoa'), ('Sociales', 'mate_gz'), ('Matemáticas', 'matematika'),
    ('Movimientos', 'mugimenduak'), ('Química', 'kimika'), ('Gráfico', 'teknika_grafikoak'),
    ('Tecnología', 'teknologia'),
]
CAMPUS = {'PA': 'Palencia', 'SG': 'Segovia', 'SO': 'Soria', 'VA': 'Valladolid', 'LEON': 'León', 'LEÓN': 'León',
          'PONFERRADA': 'Ponferrada', 'SALAMANCA': 'Salamanca', 'SALAMANCA,': 'Salamanca', 'ÁVILA': 'Ávila',
          'AVILA': 'Ávila', 'ZAMORA': 'Zamora', 'BÉJAR': 'Béjar', 'BEJAR': 'Béjar', 'SEG': 'Segovia'}


def subject(name):
    for k, sid in RULES:
        if re.search(r'\b' + k, name, re.I) if ' ' not in k else k.lower() in name.lower():
            return sid
    sys.exit(f'zutabe ezezaguna: {name!r}')


def words(pdf):
    xml = subprocess.run(['pdftotext', '-bbox', os.path.join(HERE, 'pdf', pdf), '-'], capture_output=True, text=True,
                         check=True).stdout
    for chunk in xml.split('<page ')[1:]:
        W = sorted(((float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(chunk)),
                   key=lambda w: (round(w[1]), w[0]))
        M = []   # UVa: "0" "," "2" hitz bananduak → "0,2"
        for w in W:
            if M and M[-1][4] in ('0', '0,') and w[4] in (',',) + tuple('12') and abs(w[1] - M[-1][1]) < 1 \
                    and w[0] - M[-1][2] < 2.5:
                p = M.pop()
                M.append((p[0], p[1], w[2], max(p[3], w[3]), p[4] + w[4]))
            else:
                M.append(w)
        yield M


def cluster(vals, gap):
    out = []
    for v in sorted(vals):
        if out and v - out[-1][-1] < gap:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(c) / len(c) for c in out]


def parse(uni, pdf):
    rows, cols = [], None
    for W in words(pdf):
        V = [w for w in W if VAL.match(w[4])]
        if not V:
            continue
        x0 = min(w[0] for w in V) - 3
        ytop = min(w[1] for w in V)
        xs = cluster([(w[0] + w[2]) / 2 for w in V], 3)
        band = [w for w in W if ytop - 260 < w[1] < ytop - 1]
        vert = [w for w in band if len(w[4]) > 2 and (w[3] - w[1]) > 1.5 * (w[2] - w[0]) and re.search(r'[A-Za-zÁ-ú]', w[4])]
        head = []
        if vert:
            hx = cluster([(w[0] + w[2]) / 2 for w in vert], 4)
            head = [w for w in band if min(abs((w[0] + w[2]) / 2 - c) for c in hx) < 4.5
                    and (w[3] - w[1]) >= (w[2] - w[0]) * 0.8 and re.search(r'[A-Za-zÁ-ú]', w[4])]
        if head:
            # goiburu bat bi lerrotan (ULE) → bi multzo hurbil; zutabeen arteko tartearen 0,7 baino gertuago → bat
            d = sorted(b - a for a, b in zip(hx, hx[1:]))
            step = d[len(d) // 2]
            groups = []
            for c in hx:
                if groups and c - groups[-1][-1] < 0.7 * step:
                    groups[-1].append(c)
                else:
                    groups.append([c])
            cols = []
            for g in groups:
                ws = []
                for c in g:
                    ws += sorted([w for w in head if abs((w[0] + w[2]) / 2 - c) < 4.5], key=lambda w: -w[3])
                cols.append((sum(g) / len(g), subject(' '.join(w[4] for w in ws))))
            if len(cols) != 33 or len({s for _, s in cols}) != 33:
                sys.exit(f'{uni}: {len(cols)} zutabe: {cols}')
            body = max(w[3] for w in head) + 0.5
        else:
            body = ytop - 30
        if cols is None:
            sys.exit(f'{uni}: goibururik ez')
        for x in xs:
            if min(abs(x - c) for c, _ in cols) > 4:
                sys.exit(f'{uni}: balio-zutabea {x:.0f} goibururik gabe')
        ry = cluster([(w[1] + w[3]) / 2 for w in V], 2.5)
        foot = [w[1] for w in W if w[4] in ('Página', 'Informadas', 'CV:')]   # orri-oinak
        left = [w for w in W if w[2] < x0 and (w[1] + w[3]) / 2 > body and not re.match(r'^(CV:|http|BOCYL|D\.L\.)', w[4])
                and w[1] < max(ry) + 30 and not any(abs(w[1] - f) < 2 for f in foot)
                and w[4] not in ('GRADOS', 'CAMPUS', 'CENTRO')]
        lw = defaultdict(list)
        for w in left:
            yc = (w[1] + w[3]) / 2
            lw[min(range(len(ry)), key=lambda i: abs(ry[i] - yc))].append(w)
        for i, y in enumerate(ry):
            L = sorted(lw[i], key=lambda w: (round(w[1] / 3), w[0]))
            groups = []
            for w in sorted(L, key=lambda w: w[0]):
                if groups and w[0] - max(g[2] for g in groups[-1]) < 12:
                    groups[-1].append(w)
                else:
                    groups.append([w])
            camp = sorted({CAMPUS[w[4].upper()] for w in L if w[4].upper() in CAMPUS})
            name = ' '.join(w[4] for w in sorted(groups[-1], key=lambda w: (round(w[1] / 3), w[0]))) if groups else ''
            name = re.sub(r'\s*Programas de Doble Titulación Oficial de Grados\s*', ' ', name)
            name = re.sub(r'P r o g r a m a s.*?G r a d o s', ' ', name)
            name = re.sub(r'SALAMANCA,|\bAVILA\b|\bZAMORA\b|\by(?= (DT|Enf|Mae)\b)', ' ', name)
            name = re.sub(r'^.*(EMPRESARIALES|DERECHO|CIENCIAS|SALUD|EDUCACIÓN|COMUNICACIÓN|SUPERIOR) (?=[A-Z][a-zé])', '', name)
            name = re.sub(r'\s+', ' ', name).strip()
            if not name:
                sys.exit(f'{uni}: izenik gabeko errenkada y={y:.0f}')
            w = {}
            RV = sorted([v for v in V if abs((v[1] + v[3]) / 2 - y) < 1.5], key=lambda v: v[0])
            for k, v in enumerate(RV):
                xc = (v[0] + v[2]) / 2
                # 33 balioko errenkadetan (ULE, Hezkuntza) testua ezkerrean lerrokatuta dago → ordenaren arabera
                sid = cols[k][1] if len(RV) == len(cols) else min(cols, key=lambda c: abs(c[0] - xc))[1]
                assert sid not in w, (uni, name, sid)
                w[sid] = float(v[4].replace(',', '.'))
            lang = {k: w.pop(k) for k in list(w) if k.startswith('x_')}
            for k in ('x_alemana', 'x_frantsesa'):
                if lang.get(k) != w.get('atzerri1'):
                    sys.exit(f'{uni} {name}: {k} {lang.get(k)} ≠ ingelesa {w.get("atzerri1")}')
            rows.append({'name': name, 'campus': camp, 'w': dict(sorted(w.items()))})
    return rows


def main():
    out = {u: parse(u, f) for u, f in FILES.items()}
    json.dump(out, open(os.path.join(HERE, 'haztapenak_2728.json'), 'w'), ensure_ascii=False, indent=0)
    for u, R in out.items():
        print(u, len(R), 'errenkada,', sum(len(r['w']) for r in R), 'balio')


if __name__ == '__main__':
    main()
