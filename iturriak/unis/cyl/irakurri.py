#!/usr/bin/env python3
"""Gaztela eta Leongo unibertsitate publikoen ebaki-notak (kupo orokorra) → ebakiak.json.

Erabilera: python3 irakurri.py

Lau formatu:
- UVa (`uva_<ikasturtea>.pdf`, azaroa, prozesuaren amaiera): errenkada bat kupo bakoitzeko; "General" edo "Todos" lerroa
  hartzen da. `pdftotext -bbox` (titulua zutabe batean, batzuetan bi lerrotan).
- USAL (`usal_*.pdf`, "una vez finalizado el procedimiento … listas de espera", urriaren 31; 2022an 3. zerrenda):
  "Grupo General" zutabea, etiketarekin ("prioritaria ordinaria" …). `pdftotext -layout` (bbox-ek huts egiten du).
- ULE (`ule_<urtea>.pdf`, azaroa): "General PAEU/Form.Prof." zutabea; `*` balioaren aurrean = deialdi
  extraordinarioa; izenean `**` = eskatzaile guztiak sartu ziren. `pdftotext -layout`.
- UBU (`ubu_2026_27.pdf`, "Evolución por cursos", 2026ko urria): `pdftotext`-ek ezin ditu koordenatuak atera eta gelaxka
  hutsen esanahia kolorean dago (grisa = plaza-mugarik gabe, berdea = ez zen ematen) → eskuz irakurrita (`UBU`),
  eta scriptak egiaztatzen du balio bakoitza PDFaren testuan, gradu horren lerroan, dagoela.

Banderak (gainerako paketeetan bezala): `c` = azken onartuaren nota; `f: "E"` = deialdi extraordinarioko ikasle batekin
bete zen; `f: "*"` = mugarik ez (eskatzaile lehentasundun guztiak sartu ziren: "Todos", "no prioritaria", 5,000*, `**`,
plaza-mugarik gabe), `c: null`.
"""
import html, json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf')
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')

UVA = {2024: 'uva_2024_25.pdf', 2025: 'uva_2025_26.pdf', 2026: 'uva_2026_27.pdf'}
USAL = {2022: 'usal_2022_23_web.pdf', 2023: 'usal_2023_24_finales_web.pdf', 2024: 'usal_2024_25_tras_llamamientos_web.pdf',
        2025: 'usal_2025_26_eo.pdf', 2026: 'usal_2026_27_tras_llamamientos_web.pdf'}
ULE = {2023: 'ule_2023_eo.pdf', 2024: 'ule_2024.pdf', 2025: 'ule_2025.pdf', 2026: 'ule_2026.pdf'}

# UBU, "General" zutabea, 2022-2026 (eskuz, PDFaren irudi handitutik). 'G' = grisa (plaza-mugarik gabe) → '*';
# 'V' = berdea (ez zen ematen) → None; '*' atzizkia = kupo ez-lehentasunduneko ikaslea → '*'.
# Gradu birtual/presentzialen 2022ko gelaxkak bateratuta daude (bi modalitateak gradu bakarra ziren).
UBU = {
    'Doble Grado en Derecho y Administración y Dirección de Empresas': ('8,190', '9,379', '5,000*', '7,285', '7,800'),
    'Doble Grado en Derecho y Ciencia Política y Gestión Pública': 'GGGGG',
    'Doble Grado en Ingeniería Agroalimentaria y del Medio Rural e Ingeniería de Organización Industrial': 'GGGGG',
    'Doble Grado en Ingeniería Civil y Arquitectura Técnica': 'GGGGG',
    'Doble Grado en Ingeniería Mecánica e Ingeniería Electrónica Industrial y Automática': ('11,188', '10,619', '10,921', '10,649', '10,304'),
    'Grado en Administración y Dirección de Empresas': 'GGGGG',
    'Grado en Arquitectura Técnica': 'GGGGG',
    'Grado en Ciencia Política y Gestión Pública - Virtual': 'GGGGG',
    'Grado en Ciencia Política y Gestión Pública - Presencial': 'GGGGG',
    'Grado en Ciencia y Tecnología de los Alimentos': 'GGGGG',
    'Grado en Ciencias Gastronómicas (conjunto: Burgos, León y Valladolid)': 'VVGGG',
    'Grado en Comunicación Audiovisual': ('5,000*',) * 5,
    'Grado en Derecho': ('G', 'G', 'G', 'G', '7,221*'),
    'Grado en Diseño de Videojuegos': ('8,024', '5,000*', '5,800', '6,430', '5,000*'),
    'Grado en Educación Social': ('5,474', '5,000*', '5,000*', '5,000*', '6,936*'),
    'Grado en Enfermería': ('11,012', '11,036', '11,200', '11,230', '11,048'),
    'Grado en Español: Lengua y Literatura - Virtual': ('5,000*',) * 5,
    'Grado en Español: Lengua y Literatura - Presencial': ('5,000*', 'G', 'G', 'G', 'G'),
    'Grado en Finanzas y Contabilidad': 'GGGGG',
    'Grado en Historia y Patrimonio - Virtual': ('5,000*',) * 5,
    'Grado en Historia y Patrimonio - Presencial': ('5,000*', 'G', 'G', 'G', 'G'),
    'Grado en Ingeniería Agroalimentaria y del Medio Rural': 'GGGGG',
    'Grado en Ingeniería Civil': 'GGGGG',
    'Grado en Ingeniería de la Salud': ('9,254', '9,384', '8,532', '8,922', '8,170'),
    'Grado en Ingeniería de Organización Industrial': ('G', 'G', 'G', 'G', '7,903'),
    'Grado en Ingeniería Electrónica Industrial y Automática': 'GGGGG',
    'Grado en Ingeniería Informática - Virtual': ('5,996', '5,000*', '9,387*', '5,000*', '5,000*'),
    'Grado en Ingeniería Informática - Presencial': ('5,996', '6,321', '6,762', '6,763*', '6,360'),
    'Grado en Ingeniería Mecánica': 'GGGGG',
    'Grado en Maestro de Educación Infantil': ('6,250', '5,000*', '7,781*', '6,770', '6,000'),
    'Grado en Maestro de Educación Primaria': ('6,440', '5,000*', '5,089', '7,430', '6,833'),
    'Grado en Matemática Aplicada y Computación': ('V', 'V', 'V', '10,066', '10,234'),
    'Grado en Medicina': ('V', 'V', 'V', 'V', '12,601'),
    'Grado en Pedagogía': 'GGGGG',
    'Grado en Psicología - Virtual': ('V', '7,570', '8,558', '8,705', '8,400'),
    'Grado en Psicología - Presencial': ('V', '10,259', '10,118', '9,964', '10,245'),
    'Grado en Química': ('G', 'G', 'G', 'G', '5,000*'),
    'Grado en Relaciones Laborales y Recursos Humanos': 'GGGGG',
    'Grado en Tecnologías Digitales para la Empresa': 'VGGGG',
    'Grado en Terapia Ocupacional': ('7,710*', '7,074*', '5,295', '7,000', '7,125'),
    'Grado en Turismo - Virtual': 'GGGGG',
    'Grado en Turismo - Presencial': 'GGGGG',
}


def num(s):
    return round(float(s.replace('.', ',').replace(',', '.', 1)) if s.count('.') <= 1 else float(s), 3)


def layout(name):
    return subprocess.run(['pdftotext', '-layout', os.path.join(PDF, name), '-'], capture_output=True, text=True,
                          check=True).stdout


def rec(name, campus, c, f, p=None, src=''):
    return {'name': re.sub(r'\s+', ' ', name).strip(), 'campus': campus, 'p': p, 'c': c, 'f': f, 'src': src}


# ---------- UVa ----------
UVA_CAMPUS = ('PALENCIA', 'SEGOVIA', 'SORIA', 'VALLADOLID')


def uva(year, fn):
    xml = subprocess.run(['pdftotext', '-bbox', os.path.join(PDF, fn), '-'], capture_output=True, text=True,
                         check=True).stdout
    out, campus = [], None
    for chunk in xml.split('<page ')[1:]:
        W = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(chunk)]
        hx = {}
        for w in W:
            k = w[4].upper().replace('Í', 'I')
            if k in ('TITULACION', 'TÍTULACIÓN', 'TITULACIÓN', 'NOTA', 'CUPO') and k not in hx:
                hx[k.replace('Ó', 'O')] = w
        tx = min(w[0] for k, w in hx.items() if k.startswith('TIT')) - 3
        cx = hx['CUPO'][0] - 3
        top = hx['CUPO'][1] + 4
        lines = defaultdict(list)
        for w in sorted((w for w in W if w[1] > top), key=lambda w: w[1]):
            k = next((y for y in lines if abs(y - w[1]) < 2.5), w[1])
            lines[k].append(w)
        ys = sorted(lines)
        used = set()
        for i, y in enumerate(ys):
            L = sorted(lines[y])
            left = [w for w in L if w[2] < tx + 5]
            if left and all(w[4] in UVA_CAMPUS for w in left) and len(L) == len(left):
                campus = left[0][4]
                continue
            cup = [w for w in L if cx - 2 <= w[0] < cx + 40]
            if not cup or cup[0][4] not in ('General', 'Todos'):
                continue
            NOTA = lambda w: re.fullmatch(r'\d{1,2},\d{3}', w[4])
            tit = [w for w in L if tx <= w[0] < cx - 1 and not NOTA(w)]
            nota = [w for w in L if tx <= w[0] < cx - 1 and NOTA(w)]
            desc = [w for w in L if w[0] > cx + 40]
            # bi lerrotan dagoen titulua: aurreko lerroa (kuporik gabe), ez erabilia
            j = i - 1
            while j >= 0 and ys[j] not in used and y - ys[j] < 12:
                P = sorted(lines[ys[j]])
                if any(cx - 2 <= w[0] < cx + 40 for w in P):
                    break
                tit = [w for w in P if tx <= w[0] < cx - 1 and not NOTA(w)] + tit
                nota = [w for w in P if tx <= w[0] < cx - 1 and NOTA(w)] + nota
                desc = [w for w in P if w[0] > cx + 40] + desc
                used.add(ys[j])
                j -= 1
            used.add(y)
            name = ' '.join(w[4] for w in tit)
            d = ' '.join(w[4] for w in desc)
            if cup[0][4] == 'Todos':
                c, f = None, '*'
            elif not nota:
                sys.exit(f'UVa {year}: General notarik gabe: {name}')
            elif re.search(r'no prioritaria', d, re.I):
                c, f = None, '*'
            elif re.search(r'extraordinaria', d, re.I):
                c, f = num(nota[0][4]), 'E'
            elif re.search(r'ordinaria', d, re.I):
                c, f = num(nota[0][4]), ''
            else:
                sys.exit(f'UVa {year}: deskribapen ezezaguna {d!r} ({name})')
            if campus is None:
                sys.exit('UVa: campusik ez')
            out.append(rec(name, campus.title(), c, f, src=d))
    return out


# ---------- USAL ----------
USAL_REC = re.compile(r'^(?P<name>.*?)\s{2,}(?P<p>\d{1,3})\s+(?P<v>\d{1,2}[.,]\d{3})\s*\((?P<tag>[^)]*)\)')
USAL_SKIP = re.compile(r'GRADUADO/A EN|Grupo General|Titulados|universitarios|VICERRECTORADO|UNIDAD DE|NEGOCIADO|USAL Notas|'
                       r'Página|Prioritaria:|No prioritaria:|Grupo general:|Prueba de acceso|Nota de corte|Notas de corte|'
                       r'Número de plazas|Las plazas|notas de acceso|Según el grupo|^\s*i+\s*$|^\s*45 años|PLAZAS|'
                       r'Mayores de|Deportistas|Notas corte|último listado')


def usal(year, fn):
    out, pending, started = [], '', False
    for line in layout(fn).splitlines():
        if not line.strip():
            continue
        if 'GRADUADO/A EN' in line:
            started = True
        if not started or USAL_SKIP.search(line):
            continue
        m = USAL_REC.match(line)
        if m:
            name = (pending + ' ' + m['name']).strip()
            pending = ''
            tag = m['tag'].lower()
            v = num(m['v'])
            if tag.startswith('no prioritaria'):
                c, f = None, '*'
            elif 'extraord' in tag:
                c, f = v, 'E'
            elif re.match(r'prioritaria ord', tag):
                c, f = v, ''
            else:
                sys.exit(f'USAL {year}: etiketa ezezaguna {tag!r}')
            if v == 5 and f != '*':
                c, f = None, '*'
            out.append(rec(name, None, c, f, int(m['p']), m['tag']))
            continue
        text = re.split(r'\s{3,}', line.strip())[0]
        if re.match(r'^\d', text):
            if not re.fullmatch(r'\d{1,2}[.,]\d{3} \([^)]*\)', text):
                sys.exit(f'USAL {year}: lerro ulertezina {line!r}')
            continue    # beste kupo baten balioa bakarrik (tituludunak…)
        if out and not pending and (out[-1]['name'].count('(') > out[-1]['name'].count(')') or text.startswith('(')
                                    or text.count(')') > text.count('(')
                                    or re.search(r'\b(y|de|e|en|del|la)$', out[-1]['name'])):
            out[-1]['name'] = re.sub(r'\s+', ' ', out[-1]['name'] + ' ' + text)
        else:
            pending = (pending + ' ' + text).strip()
    if pending:
        sys.exit(f'USAL {year}: soberan {pending!r}')
    return out


# ---------- ULE ----------
ULE_REC = re.compile(r'(?P<name>(?:PCEO|G\.|G\s).*?)\s{2,}(?P<p>\d{1,3})\s+(?P<s>\*\s*)?(?P<v>\d{1,2}[.,]\d{3})')


def ule(year, fn):
    out, seen = [], set()
    for line in layout(fn).splitlines():
        m = ULE_REC.search(line)
        if not m:
            continue
        name = m['name'].strip()
        allin = name.endswith('**')
        name = name.rstrip('* ').strip()
        if name in seen:
            continue        # gradu bikoitz batzuk bi zentrotan agertzen dira
        seen.add(name)
        v = num(m['v'])
        if allin or v == 5:
            c, f = None, '*'
        elif m['s']:
            c, f = v, 'E'
        else:
            c, f = v, ''
        out.append(rec(name, None, c, f, int(m['p'])))
    return out


# ---------- UBU ----------
def ubu():
    txt = layout('ubu_2026_27.pdf')
    lines = {}
    for line in txt.splitlines():
        m = re.match(r'^\s*(\d{1,3})\s{2,}((?:Doble )?Grado .*?)(?:\s{2,}|$)', line)
        if m:
            lines[m[2].strip()] = (int(m[1]), line)
    out = defaultdict(list)
    if set(lines) != set(UBU):
        sys.exit(f'UBU: izenak ez datoz bat: {set(lines) ^ set(UBU)}')
    for name, cells in UBU.items():
        p, line = lines[name]
        for year, cell in zip(range(2022, 2027), cells):
            if cell == 'V':
                continue
            if cell == 'G':
                c, f = None, '*'
            else:
                v = num(cell.rstrip('*'))
                if cell.endswith('*') or v == 5:
                    c, f = None, '*'
                else:
                    c, f = v, ''
                # egiaztapena: balioa PDFeko testuan (gradu-lerroan edo, gelaxka bateratuetan, inguruan)
                if cell not in line and cell not in txt:
                    sys.exit(f'UBU {name} {year}: {cell} ez dago testuan')
            out[year].append(rec(name, None, c, f, p if year == 2026 else None, cell))
    return out


def main():
    data = {'uva': {}, 'usal': {}, 'ule': {}, 'ubu': {}}
    for y, fn in UVA.items():
        data['uva'][str(y)] = uva(y, fn)
    for y, fn in USAL.items():
        data['usal'][str(y)] = usal(y, fn)
    for y, fn in ULE.items():
        data['ule'][str(y)] = ule(y, fn)
    for y, L in ubu().items():
        data['ubu'][str(y)] = L
    for u, Y in data.items():
        for y, L in Y.items():
            names = [(r['name'], r['campus']) for r in L]
            dup = {n for n in names if names.count(n) > 1}
            if dup:
                sys.exit(f'{u} {y}: bikoiztuak {dup}')
        print(u, ' '.join(f'{y}:{len(L)}' for y, L in sorted(Y.items())))
    json.dump(data, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=0, sort_keys=True)


if __name__ == '__main__':
    main()
