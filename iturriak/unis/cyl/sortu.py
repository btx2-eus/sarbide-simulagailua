#!/usr/bin/env python3
"""Gaztela eta Leongo unibertsitate publikoen paketea (UBU, ULE, USAL, UVa; aurre-matrikula bakarra) → pack.json.

Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py
           python3 sortu.py --txostena   (gradu bakoitzaren loturak: haztapen-errenkada eta aurreko urteak)

Graduak: 2026ko ebaki-noten zerrendak (unibertsitate bakoitzarena). Aurreko urteak eta haztapen-errenkadak izenaren
token-multzoarekin lotzen dira (azentu, laburdura eta campus-parentesirik gabe), campus berean; salbuespenak eskuz
(`W_ALIAS`, `PCEO`). UVaren plazak `uva_plazas_2026.pdf`-tik; besteenak ebaki-noten PDFetatik.
"""
import json, os, re, subprocess, sys, unicodedata
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
UNIS = ('ubu', 'ule', 'usal', 'uva')
LABEL = {'ubu': 'UBU', 'ule': 'ULE', 'usal': 'USAL', 'uva': 'UVa'}
STOP = {'grado', 'grados', 'go', 'g', 'en', 'de', 'del', 'la', 'las', 'los', 'el', 'y', 'e', 'doble', 'dt',
        'programa', 'titulacion', 'oficial', 'su', 'sus', 'a', 'al', 'conjunto', 'burgos', 'valladolid', 'presencial',
        'semipresencial', 'semiprese', 'maestro', 'sede', 'ca', 'pendiente', 'acsucyl', 'dgui', 'jcyl'}
ABBR = {'ing': 'ingenieria', 'cc': 'ciencias', 'admon': 'administracion', 'direc': 'direccion', 'direcc': 'direccion',
        'nat': 'natural', 'agra': 'agrarias', 'rrhh': 'recursos humanos', 'rr': 'recursos', 'hh': 'humanos',
        'rel': 'relaciones', 'ind': 'industrial', 'aut': 'automatica', 'min': 'minerales', 'rec': 'recursos',
        'hum': 'humanos', 'sist': 'sistemas', 'int': 'interactivas', 'ed': 'educacion', 'traduc': 'traduccion',
        'interpret': 'interpretacion', 'pymes': 'gestion pequenas medianas empresas', 'agrolaimentaria': 'agroalimentaria',
        'mercado': 'mercados', 'coreano': 'coreanos', 'japones': 'japoneses', 'interact': 'interactivas', 'autom': 'automatica', 'online': 'virtual', 'tecnologia': 'tecnologias', 'musica': 'musica',
        'arquitectura': 'arquitectura', 'fundamentos': 'fundamentos', 'medio': 'medio'}
CITY = {'avila': 'Ávila', 'zamora': 'Zamora', 'bejar': 'Béjar', 'ponferrada': 'Ponferrada', 'palencia': 'Palencia',
        'leon': 'León', 'segovia': 'Segovia', 'soria': 'Soria'}
DEFAULT_CAMPUS = {'ubu': 'Burgos', 'ule': 'León', 'usal': 'Salamanca'}

# 2026ko izena (irakurri.py) → haztapen-errenkadaren izena, token-lotura automatikoak huts egiten duenean
W_ALIAS = {
    ('usal', 'Audiología'): 'Audiología General',
    ('usal', 'Estudios de Asia Oriental Chino'): 'Estudios de Asia Oriental',
    ('usal', 'Estudios de Asia Oriental Coreanos'): 'Estudios de Asia Oriental',
    ('usal', 'Estudios de Asia Oriental Japoneses'): 'Estudios de Asia Oriental',
    ('usal', 'Administración y Dirección de Empresas-Traduc. e Interpret.'):
        'DT Grado Administración y Dirección de Empresas y Grado en Traducción e Interpretación',
    ('usal', 'Gestión de PYMES-Relaciones Laborales y Recursos Humanos'):
        'DT Grado en Gestión de Pequeñas y Medianas Empresas y Grado en Relaciones Laborales y RR.HH.',
    ('usal', 'Información y Documentación-Ciencia Política y Admón. P.'):
        'DT Grado en Información y Documentación y Grado en Ciencia Política y Administración Pública',
    ('usal', 'Ciencia Política y Administración Pública'): 'Ciencia Política y en Administración Pública',
}
# ULEren PCEOek ez dute errenkada propiorik BOCYLeko taulan → bi graduen haztapen altuena ikasgai bakoitzeko (oharra)
PCEO = {
    'PCEO G. CC. AMBIENTALES Y G. ING. FORESTAL Y MEDIO NAT. (LEÓN)': (
        'Ciencias Ambientales + Ingeniería Forestal y del Medio Natural', ['Ciencias Ambientales', 'Ingeniería Forestal y del Medio Natural']),
    'PCEO G. HISTORIA E HISTORIA DEL ARTE': ('Historia + Historia del Arte', ['Historia', 'Historia del Arte']),
    'PCEO G. DERECHO Y G. ADMON. Y DIRECC. EMPRESAS': (
        'Derecho + Administración y Dirección de Empresas', ['Derecho', 'Administración y Dirección de Empresas']),
    'PCEO G. ADMÓN. Y DIREC. DE EMPRESAS Y G. DERECHO': (
        'Administración y Dirección de Empresas + Derecho', ['Administración y Dirección de Empresas', 'Derecho']),
    'PCEO G. ING. ELÉCTRICA Y G. ING. ENERGÍA': (
        'Ingeniería Eléctrica + Ingeniería de la Energía', ['Ingeniería Eléctrica', 'Ingeniería de la Energía']),
    'PCEO G. ING. MINERA E ING. DE LA ENERGÍA': (
        'Ingeniería Minera + Ingeniería de la Energía', ['Ingeniería Minera', 'Ingeniería de la Energía']),
}
# USALek onarpenerako eskatzen duen ingelesa (requisitos_idiomaticos_matricula_2026_27.pdf); gaztelania-baldintzak
# Batxilergoa gaztelaniaz egin dutenentzat ez dira aplikatzen → ez dira jartzen. Beste hiru unibertsitateek ez dute halakorik.
REQ = {('usal', 'Estudios Globales/Global Studies'): ('B2', (' (edo batxilergoa ingelesez egina)', ' (o haber cursado el bachillerato en inglés)')),
       ('usal', 'Antropología'): ('B1', ('', '')),
       ('usal', 'Estudios Ingleses'): ('B1', ('', '')),
       ('usal', 'Estudios de Asia Oriental'): ('A2', ('', ''))}
# haztapen-taulako izen okerrak edo laburrak
NAME_FIX = {'Ciencia Política y en Administración Pública': 'Ciencia Política y Administración Pública',
            'Audiología General': 'Audiología', 'Gestión Pequeñas y Medianas Empresas': 'Gestión de Pequeñas y Medianas Empresas'}
# aurreko urteetako izen desberdinak (unibertsitatea, 2026ko izena) → aurreko izena
PREV_ALIAS = {
    ('ule', 'G. ING. GEOTECNOLOGÍAS Y TOPOGRAFÍA (PONFERRADA)'): 'G. ING. GEOMÁTICA Y TOPOGRAFÍA (PONFERRADA)',
}


def strip(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def tokens(name, virtual=True):
    s = strip(name)
    s = re.sub(r'\([^()]*\b(?:avila|zamora|bejar|ponferrada|palencia|leon|segovia|soria|valladolid)\b[^()]*\)', ' ', s)   # campusa
    s = re.sub(r'\(conjunto[^)]*\)', ' ', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    out = []
    for t in s.split():
        out += ABBR.get(t, t).split()
    return frozenset(t for t in out if t not in STOP and len(t) > 1 and (virtual or t != 'virtual'))


def jac(a, b):
    return len(a & b) / len(a | b) if a | b else 0


CAMPUS_FIX = {('usal', 'Seguridad'): 'Ávila'}   # zerrendan campusik gabe; BOCYLeko taulan Ávila


def campus_of(u, r):
    if (u, r['name']) in CAMPUS_FIX:
        return CAMPUS_FIX[(u, r['name'])]
    if u == 'usal' and r['name'].startswith('Gestión del Turismo'):
        return 'Ávila'      # 2022-2024: "(… de Ávila)" gabe
    if u == 'uva':
        m = re.search(r'\((PALENCIA|SEGOVIA|SORIA|VALLADOLID)\)', r['name'])
        return m[1].title() if m else r['campus']
    if u == 'ubu':
        return 'Burgos'
    if u == 'ule' and not re.search(r'\((LEÓN|PONFERRADA)\)', r['name']) and re.search(
            r'FISIOTERAPIA|NUTRICIÓN|PODOLOGÍA|GEOMÁTICA|GEOTECNOLOG|FORESTAL Y DEL MEDIO', r['name']):
        return 'Ponferrada'    # urte batzuetan "(PONFERRADA)" gabe
    for t, c in CITY.items():
        if re.search(r'\([^)]*\b' + t + r'\b[^)]*\)', strip(r['name'])):
            return c
    return DEFAULT_CAMPUS[u]


def uva_places():
    txt = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, 'pdf', 'uva_plazas_2026.pdf'), '-'],
                         capture_output=True, text=True, check=True).stdout
    out, campus, pending, cont = [], None, '', None
    for line in txt.splitlines():
        s = line.rstrip()
        t = s.strip()
        if not t or re.search(r'Página|CURSO 20|PLAZAS OFERTADAS', t):
            continue
        m = re.fullmatch(r'(?:Continua )?(PALENCIA|SEGOVIA|SORIA|VALLADOLID)', t)
        if m:
            campus = m[1].title()
            continue
        if not s.startswith(' ') and not t.startswith('Programa'):
            continue    # zentroa
        m = re.match(r'^(.*?)\s+(\d{1,3})$', t)
        if m and m[1]:
            out.append({'name': (pending + ' ' + m[1]).strip(), 'campus': campus, 'p': int(m[2])})
            # izena hurrengo lerroan jarraitzen du ("… Dirección de" / "Empresas")
            pending, cont = '', (out[-1] if re.search(r'\b(de|y|en|e|la|del|Grado|Recursos)$', m[1]) else None)
        elif re.fullmatch(r'\d{1,3}', t):
            out.append({'name': pending, 'campus': campus, 'p': int(t)})
            pending, cont = '', out[-1]
        elif cont is not None:
            cont['name'] += ' ' + t
            cont = None
        else:
            pending = (pending + ' ' + t).strip()
    for r in out:
        r['name'] = re.sub(r'\s*\((?:Presencial|Semipresencial|Sede|Pendiente)[^)]*\)', '', r['name'])
        m = re.search(r'\(Sede (\w+)\)', r['name'])
    return out


def clean(name):
    s = re.sub(r'^(?:Gº|DT Grado|Grado|G\.) en ', '', name.strip())
    s = re.sub(r'^DT Grado ', '', s)
    s = re.sub(r'^y ', '', s)
    s = re.sub(r' y (?:Gº|Grado) (?:en )?', ' + ', s)
    s = re.sub(r'\s*\((?:EPZ|EPS|ETSII|EU|Facultad|Avila)[^)]*\)', '', s)
    s = s.replace('Ingenieria', 'Ingeniería').replace(' Ing. ', ' Ingeniería ')
    return re.sub(r'\s+', ' ', s).strip()


def slug(s):
    return re.sub(r'_+', '_', re.sub(r'[^a-z0-9]+', '_', strip(s))).strip('_')[:60]


def main():
    E = json.load(open(os.path.join(HERE, 'ebakiak.json')))
    H = json.load(open(os.path.join(HERE, 'haztapenak_2728.json')))
    report = '--txostena' in sys.argv
    problems, degrees, weights, wid = [], [], {}, {}

    def wrow(u, row_w, label):
        key = json.dumps(row_w, sort_keys=True)
        if key not in wid:
            wid[key] = f'R{len(wid) + 1}'
            weights[wid[key]] = row_w
        return wid[key]

    UP = uva_places()
    for u in UNIS:
        rows = H[u]
        for r in E[u]['2026']:
            camp = campus_of(u, r)
            k = tokens(r['name'])
            # --- haztapenak
            note = None
            if (u, r['name']) in W_ALIAS:
                cand = [w for w in rows if w['name'] == W_ALIAS[(u, r['name'])]]
            elif u == 'ule' and r['name'] in PCEO:
                cand = []
            else:
                kv = tokens(r['name'], virtual=False)
                cand = [w for w in rows if tokens(w['name'], virtual=False) == kv
                        and (not w['campus'] or camp in w['campus'])]
            if len(cand) > 1 and all(w['w'] == cand[0]['w'] for w in cand):
                cand = cand[:1]
            if u == 'ule' and r['name'] in PCEO:
                disp, parts = PCEO[r['name']]
                comp = [next(w for w in rows if w['name'] == p) for p in parts]
                ww = {}
                for c in comp:
                    for s_, v in c['w'].items():
                        ww[s_] = max(ww.get(s_, 0), v)
                wname = None
                note = 'pceo'
            elif len(cand) != 1:
                problems.append(f'{u} {camp} {r["name"]}: {len(cand)} haztapen-errenkada '
                                f'{[w["name"] for w in cand] or sorted(rows, key=lambda w: -jac(k, tokens(w["name"])))[0]["name"]}')
                continue
            else:
                ww, wname = cand[0]['w'], cand[0]['name']
            # --- izena
            if u == 'ubu':
                disp = clean(re.sub(r'^Doble Grado en ', '', r['name']))
                disp = re.sub(r' - (Virtual|Presencial)$', lambda m: f' ({m[1].lower()})', disp)
                if r['name'].startswith('Doble'):
                    disp = 'Doble Grado en ' + disp
                disp = disp.replace(' (conjunto: Burgos, León y Valladolid)', '')
            elif u == 'usal' and 'Asia Oriental' in r['name']:
                disp = r['name'].replace('Oriental ', 'Oriental: ')
            elif note != 'pceo':
                disp = clean(NAME_FIX.get(wname, wname))
            if u == 'usal' and re.search(r'Ed\. Primaria|Educación Primaria-', r['name']):
                disp = 'Educación Primaria + Educación Infantil'
            # --- aurreko urteak
            h = {}
            pk = tokens(PREV_ALIAS.get((u, r['name']), r['name']))
            for y in sorted(E[u]):
                L = [x for x in E[u][y] if campus_of(u, x) == camp and tokens(x['name']) in (k, pk)]
                if len(L) > 1:   # ULE: "Derecho + ADE" eta "ADE + Derecho" PCEO desberdinak dira → ordena ere bai
                    L = [x for x in L if re.sub(r'\W', '', strip(x['name'])) == re.sub(r'\W', '', strip(r['name']))] or L
                if len(L) > 1:
                    problems.append(f'{u} {camp} {r["name"]} {y}: {len(L)} lerro')
                if L:
                    x = L[0]
                    h[y] = {'p': None, 'c': x['c'], 'f': x['f']}
            # --- plazak
            p = r['p']
            if u == 'uva':
                P = [x for x in UP if x['campus'] == camp and tokens(x['name']) == k]
                if len(P) != 1:
                    P = [x for x in UP if x['campus'] == camp and jac(tokens(x['name']), k) >= 0.75]
                if len(P) != 1:
                    problems.append(f'uva {camp} {r["name"]}: {len(P)} plaza-lerro')
                else:
                    p = P[0]['p']
            h['2026']['p'] = p
            d = {'key': f'{u}_{slug(disp)}', 'campus': {'eus': f'{LABEL[u]} · {camp}', 'cas': f'{LABEL[u]} · {camp}'},
                 'eus': disp, 'cas': disp, 'w': [wrow(u, ww, disp)], 'h': h}
            notes = []
            if note == 'pceo':
                notes.append(('ULEk ez du haztapen-errenkada berezirik argitaratzen PCEO honetarako: bi graduen '
                              'haztapen altuena hartu da ikasgai bakoitzeko (estimazioa).',
                              'La ULE no publica fila de ponderaciones propia para este PCEO: se toma la ponderación más '
                              'alta de los dos grados en cada materia (estimación).'))
            if 'Gastronómicas' in disp:
                notes.append(('Gradu bateratua (UBU, ULE eta UVa); unibertsitate bakoitzak bere plazak ditu.',
                              'Grado conjunto (UBU, ULE y UVa); cada universidad oferta sus propias plazas.'))
            if u == 'usal' and '2022' in h:
                notes.append(('USAL 2022: 3. zerrendako nota (iraila); beste urteetan, itxarote-zerrenden ondorengoa.',
                              'USAL 2022: nota del tercer listado (septiembre); en los demás años, tras las listas de espera.'))
            if u == 'ule' and r['name'] == 'G. TRABAJO SOCIAL':
                notes.append(('Zentro atxikia (Trabajo Social Unibertsitate Eskola, León): galdetu zentroan matrikularen prezioa.',
                              'Centro adscrito (Escuela Universitaria de Trabajo Social, León): consulta en el centro el precio de matrícula.'))
            if u == 'usal' and r['name'].startswith('Piloto'):
                notes.append(('Zentro atxikia (Adventia): galdetu zentroan bertako baldintzak (osasun-ziurtagiria…) eta hegaldi-prestakuntzaren kostua.',
                              'Centro adscrito (Adventia): consulta en el centro sus requisitos propios (certificado médico…) y el coste de la formación en vuelo.'))
            rq = REQ.get((u, r['name'].split(' Chino')[0].split(' Coreanos')[0].split(' Japoneses')[0]))
            if rq:
                lvl, extra = rq
                d['req'] = {'eus': f'Ingelesa {lvl} egiaztatu behar da onarpenerako{extra[0]} (USAL, "Requisitos idiomáticos 2026/27").',
                            'cas': f'Hay que acreditar inglés {lvl} para la admisión{extra[1]} (USAL, "Requisitos idiomáticos 2026/27").'}
            if notes:
                d['note'] = {'eus': ' '.join(a for a, _ in notes), 'cas': ' '.join(b for _, b in notes)}
            degrees.append(d)
            if report:
                print(f"{u} {camp:10} {disp[:60]:60} p={p} W={wname or 'PCEO'} | " + ' '.join(
                    f"{y}:{v['c'] if v['f'] != '*' else '*'}{v['f'] if v['f'] == 'E' else ''}" for y, v in sorted(h.items())))
    # Gradu bera campus batean baino gehiagotan → gakoa bera; aplikazioan id = cyl_<gakoa>, beraz bakarra izan behar du.
    # Azkenak gakoa gordetzen du (lehen aplikazioak hura erakusten zuen: gordetako hautaketek bera esan nahi dute);
    # besteei campusa eransten zaie (adib. usal_enfermeria_avila).
    seen = set()
    for d in reversed(degrees):
        if d['key'] in seen:
            d['key'] = f"{d['key']}_{slug(d['campus']['cas'].split(' · ')[-1])}"
        seen.add(d['key'])
    keys = defaultdict(list)
    for d in degrees:
        keys[d['key']].append(d['campus']['cas'])
    for kk, v in keys.items():
        if len(v) > 1:
            problems.append(f'gako bikoiztua {kk}: {v}')
    if problems:
        print('\n'.join(problems))
        sys.exit(f'{len(problems)} arazo')
    uni = {
        'code': 'cyl',
        'short': {'eus': 'Gaztela eta Leon', 'cas': 'Castilla y León'},
        'pub': {'eus': 'Gaztela eta Leongo unibertsitate publikoek', 'cas': 'las universidades públicas de Castilla y León'},
        'name': {'eus': 'Gaztela eta Leongo unibertsitate publikoak (aurre-matrikula bakarra)',
                 'cas': 'Universidades públicas de Castilla y León (preinscripción única)'},
        'comm': {'eus': 'Gaztela eta Leon', 'cas': 'Castilla y León'},
        'max': 12,
        'src': {'cuts': 'https://www.usal.es/notas-de-corte',
                'weights': 'https://www.usal.es/ponderaciones',
                'prein': 'https://www.ubu.es/acceso-admision-y-matricula/admision/admision-grado'},
        # LHko lehentasunik ez: PAU eta goi-mailako zikloak talde berean, deialdiaren eta notaren arabera (UVa, Criterios de adjudicación); egiaztatua 2026-12-02
        'fpPrio': False,
        'fpSrc': 'https://www.uva.es/2.estudios/2.03.grados/_documentos/Criterios-de-adjudicacion-de-plazas.-Estudios-de-grado.pdf',
        'checked': '2026-12-02',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    only26 = sum(1 for d in degrees if list(d['h']) == ['2026'])
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada; 2026 bakarrik:', only26,
          '; baldintzak:', sum('req' in d for d in degrees))


if __name__ == '__main__':
    main()
