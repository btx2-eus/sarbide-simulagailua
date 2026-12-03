"""Madrilgo barruti bakarreko (DUM: UCM, UAM, UAH, UC3M, UPM, URJC) datu-paketea sortzen du: pack.json.

Urratsak (karpeta honetan):
  python3 ebakiak.py 2026 NotasCorte_DUM_2026_septiembre.pdf > ebakiak_2026.jsonl   (urte bakoitzeko)
  python3 haztapenak.py Ponderaciones_2027_2028.pdf > haztapenak_2027_2028.json
  python3 sortu.py
Graduak azken urteko zerrendatik (zentro atxikiak kanpo); aurreko urteak kodearen bidez (kodeak egonkorrak dira).
Haztapenak izenaren bidez lotzen dira (unibertsitatea + osagaiak); lotzen ez direnak MAP-en, eskuz.
"""
import json, os, re, sys, unicodedata, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = [2022, 2023, 2024, 2025, 2026]
UNIS = ('UAH', 'UAM', 'UC3M', 'UCM', 'UPM', 'URJC')
RAMA = {'Artes y Humanidades': 1, 'Ciencias': 2, 'Ciencias de la Salud': 3, 'Ciencias Sociales y Jurídicas': 4,
        'Ingeniería y Arquitectura': 5}

# PDFan lerro batean baino gehiagotan zatitutako izenak (parserrak gaizki biltzen dituenak)
NAME_FIX = {
    '0320': 'Ingeniería en Tecnología Minera / Ing. Geológica / Ing. Mineralúrgica y Metalúrgica de las Materias Primas / Ing. en Recursos Energéticos, Combustibles y Explosivos',
    '0347': 'Ingeniería en Tecnologías Aeroespaciales',
    '0779': 'Ingeniería en Tecnología de Telecomunicación (Mención Sistema de Telecomunicación) - Ingeniería Aeroespacial (Mención Aeronavegación) (Fuenlabrada)',
}

# kodea → haztapen-taulako lerroa, automatikoki lotzen ez direnentzat (egiaztatua 2026-12-01)
MAP = {
    '0140': 'Derecho - Administración y Dirección de Empresas (UCM)',
    '0196': 'European Studies (UCM)',
    '0138': 'Administración y Dirección de Empresas (UCM-HWR Berlín- Título Internacional)',
    '0107': 'Derecho (UCM - Sorbona- Título Internacional)',
    '0139': 'Economía (UCM-Sorbona- Título Internacional)',
    '0201': 'Estudios de Asia y África - Árabe, Chino y Japonés (UAM)',
    '0202': 'Estudios de Asia y África - Árabe, Chino y Japonés (UAM)',
    '0203': 'Estudios de Asia y África - Árabe, Chino y Japonés (UAM)',
    '0277': 'Ciencia Política y Administración Pública (UAM)',
    '0278': 'Ciencia Política y Administración Pública (UAM)',
    '0273': 'Derecho (UAM)', '0274': 'Derecho (UAM)', '0275': 'Derecho (UAM)', '0276': 'Derecho (UAM)',
    '0253': 'Ingeniería de Tecnologías de Telecomunicación (UAM)',
    '0430': 'Fundamentos de Arquitectura y Urbanismo (UAH)',
    '0446': 'Ingeniería en Tecnologías de la Telecomunicación (UAH)',
    '0452': 'Ingeniería en Tecnologías Industriales (UAH)',
    '0597': 'Ingeniería Informática PARS (*) (UC3M)',
    '0598': 'Ingeniería en Tecnologías de Telecomunicación PARS (*) (UC3M)',
    '0599': 'Ingeniería en Tecnologías Industriales PARS (*) (UC3M)',
    '0390': 'Ingeniero/a en Diseño Industrial PARS (*) (UPM)',
    '0347': 'Ingeniería en Tecnologías Aeroespaciales (UPM)',
    '0681': 'Educación Primaria (URJC) (con menciones/ inglés/ semipresencial)',
    '0682': 'Educación Primaria (URJC) (con menciones/ inglés/ semipresencial)',
    '0683': 'Educación Primaria (URJC) (con menciones/ inglés/ semipresencial)',
    '0877': 'Derecho - Relaciones Internacionales (URJC) (Opción inglés)',
    '0881': 'Relaciones Laborales y Recursos Humanos - Trabajo Social (URJC)',
    '0332': 'Ingeniería en Tecnologías para la Sociedad de la Información (UPM)',
    '0368': 'Diseño de Moda - Comercio (Interuniversitario UPM - UCM)',
    '0577': 'Periodismo - Humanidades Digitales (UC3M)',
    '0813': 'Gestión e Ingeniería de Servicios (URJC) (presencial/ semipresencial) (URJC)',
    '0845': 'Gestión e Ingeniería de Servicios (URJC) (presencial/ semipresencial) (URJC)',
    '0369': 'Ingeniería Geomática - Tecnologías de la Información Geoespacial (UPM)',
    '0561': 'Administración de Empresas (UC3M)',
    '0391': 'Ingeniero/a en Geomática PARS (*) (UPM)',  # titulazio bikoitza ESCPrekin: UC3Mren ADEren haztapenak
}

ABBR = [(r'\bADE\b', 'Administración y Dirección de Empresas'), (r'Admón\.', 'Administración'),
        (r'RR\.\s?HH\.?', 'Recursos Humanos'), (r'\bCC\.', 'Ciencias'), (r'\bIng\.', 'Ingeniería'),
        (r'Relac\. Internac\.', 'Relaciones Internacionales'), (r'\bCom\.', 'Comunicación'), (r'\bGest\b', 'Gestión'),
        (r'\bLL\b', 'Lenguas'), (r'\bCult\.', 'Cultura'), (r'\bEd\.', 'Educación'), (r'Interpretración', 'Interpretación'),
        (r'Ingeiero', 'Ingeniero'), (r'Internaciones', 'Internacionales')]
STOP = {'de', 'del', 'la', 'las', 'los', 'el', 'en', 'y', 'e', 'a', 'grado', 'doble'}


def ascii_(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def norm(s):
    for a, b in ABBR:
        s = re.sub(a, b, s)
    toks = re.findall(r'[a-z0-9]+', ascii_(s))
    return ' '.join(t for t in toks if t not in STOP)


def comps(name, keep_paren=False):
    if not keep_paren:
        name = re.sub(r'\s*\([^()]*\)', '', name)
    return frozenset(norm(c) for c in re.split(r'\s+-\s*|\s*-\s+', name) if norm(c))


def wkey_base(k):
    b = re.sub(r'\((?:[^()]*\b(?:UAH|UAM|UC3M|UCM|UPM|URJC)\b[^()]*)\)', '', k)
    return re.sub(r'(-\s*|\s+)(UAH|UAM|UC3M|UCM|UPM|URJC)\s*$', '', b).strip()


PLACES = {'mostoles': 'Móstoles', 'fuenlabrada': 'Fuenlabrada', 'vicalvaro': 'Vicálvaro', 'alcorcon': 'Alcorcón',
          'aranjuez': 'Aranjuez', 'madrid': 'Madrid', 'madrid quintana': 'Madrid (Quintana)', 'guadalajara': 'Guadalajara',
          'colmenarejo': 'Colmenarejo', 'leganes': 'Leganés', 'getafe': 'Getafe', 'torrejon ardoz': 'Torrejón de Ardoz',
          'campus villalba': 'Villalba', 'puerta toledo': 'Puerta de Toledo'}
DEFAULT_PLACE = {'UAH': 'Alcalá de Henares'}  # UCM, UAM, UPM: Madril hiria (ez da idazten)


def place_of(name):
    found = None
    for p in re.findall(r'\(([^()]*)\)', name):
        k = norm(p.replace('-', ' '))
        if k in PLACES:
            found = PLACES[k]
            name = name.replace(f'({p})', '')
    return re.sub(r'\s+', ' ', name).replace(' - ', ' - ').strip(' -'), found


def main():
    W = json.load(open(os.path.join(HERE, 'haztapenak_2027_2028.json')))
    weights, notes = W['weights'], W['footnotes']
    # index of weight rows by university and component set (with and without other parentheticals)
    widx = {}
    for k in weights:
        us = [u for u in UNIS if re.search(r'\b' + u + r'\b', k)]
        base = wkey_base(k)
        for c in {comps(base), comps(base, keep_paren=True)}:
            for u in us:
                widx.setdefault(u, {}).setdefault(c, []).append(k)
    rows = {y: {} for y in YEARS}
    for y in YEARS:
        for line in open(os.path.join(HERE, f'ebakiak_{y}.jsonl')):
            r = json.loads(line)
            if not r['adsc']:
                rows[y][r['code']] = r
    cur = rows[YEARS[-1]]
    # single-degree branches per university (for double degrees)
    ramas = {}
    for r in cur.values():
        if r['sec'] in RAMA:
            ramas.setdefault(r['uni'], {})[comps(NAME_FIX.get(r['code'], r['name']))] = RAMA[r['sec']]
    degs, used, unmatched, fuzzy = [], {}, [], []
    for code, r in sorted(cur.items()):
        name = NAME_FIX.get(code, r['name'])
        u = r['uni']
        if code in MAP:
            wk = MAP[code]
        else:
            cands = widx.get(u, {})
            hit = cands.get(comps(name, keep_paren=True)) or cands.get(comps(name))
            if not hit:  # double degrees written 'A y B' / 'A e B' (UC3M, UPM)
                bare = re.sub(r'\s*\([^()]*\)', '', name)
                for m in re.finditer(r' (y|e) ', bare):
                    alt = frozenset(norm(x) for x in (bare[:m.start()], bare[m.end():]))
                    if alt in cands:
                        hit = cands[alt]
                        break
            if not hit:
                cs = comps(name)
                same_n = [c for c in cands if len(c) == len(cs)]
                j = ' | '.join(sorted(cs))
                best = max(same_n, key=lambda c: difflib.SequenceMatcher(None, j, ' | '.join(sorted(c))).ratio(), default=None)
                if best and difflib.SequenceMatcher(None, j, ' | '.join(sorted(best))).ratio() >= 0.9:
                    hit = cands[best]
                    fuzzy.append((code, name, hit[0]))
            if not hit:
                unmatched.append((code, u, name))
                continue
            # several rows (e.g. option in English, international title): closest full name wins
            full = norm(name)
            hit = sorted(set(hit))
            special = ('Título Internacional', 'Sorbona', 'Berlín', 'TAI', 'PARS', 'Cisneros', 'Centro Superior')
            plain = [k for k in hit if not any(t in k and t not in name for t in special)]
            hit = plain or hit
            mine = [k for k in hit if re.search(r'[-)]\s*' + u + r'\s*$', k)]  # joint degrees listed once per university
            hit = mine or hit
            wk = max(hit, key=lambda k: difflib.SequenceMatcher(None, full, norm(wkey_base(k))).ratio())
        if wk not in weights:
            raise SystemExit(f'MAP {code}: {wk!r} not in the weights table')
        disp, place = place_of(name)
        place = place or DEFAULT_PLACE.get(u)
        if place == 'Madrid':
            place = None
        campus = {'eus': f'{u} · {place.replace("Madrid", "Madril")}' if place else u,
                  'cas': f'{u} · {place}' if place else u}
        if r['sec'] in RAMA:
            rama = [RAMA[r['sec']]]
        else:
            rama = sorted({ramas.get(u, {}).get(frozenset([c])) for c in comps(name)} - {None})
        h = {}
        for y in YEARS:
            o = rows[y].get(code)
            if o and o['uni'] == u and isinstance(o['c'], float):
                h[str(y)] = {'p': None, 'c': o['c'], 'f': '*' if o['star'] else ''}
        if not h.get(str(YEARS[-1])):
            continue
        row = 'R' + str(len(used) + 1) if wk not in used else used[wk]
        used[wk] = row
        d = {'key': 'c' + code, 'campus': campus, 'eus': disp, 'cas': disp, 'w': [row], 'rama': rama, 'h': h}
        req = reqs(u, disp)
        if req:
            d['req'] = req
        if '2' in notes.get(wk, []):
            d['note'] = {'eus': 'Bigarren atzerriko hizkuntza: frantsesa bakarrik haztatzen da.',
                         'cas': 'Segunda lengua extranjera: solo pondera el francés.'}
        degs.append(d)
    if unmatched:
        print('Lotu gabe (gehitu MAP-en):', file=sys.stderr)
        for x in unmatched:
            print('  ', *x, file=sys.stderr)
        raise SystemExit(1)
    pack = {
        'uni': {
            'code': 'madrid',
            'short': {'eus': 'Madril', 'cas': 'Madrid'},
            'pub': {'eus': 'Madrilgo Erkidegoak', 'cas': 'la Comunidad de Madrid'},
            'name': {'eus': 'Madrilgo unibertsitate publikoak (barruti bakarra)', 'cas': 'Universidades públicas de Madrid (distrito único)'},
            'comm': {'eus': 'Madril', 'cas': 'Madrid'},
            'max': 12,
            'src': {'cuts': 'https://www.uc3m.es/grado/admision/notas-corte',
                    'weights': 'https://www.comunidad.madrid/docs/2026-11/ponderaciones-27-28_10-11-26.pdf',
                    'prein': 'https://www.comunidad.madrid/educacion/solicitud-plaza-universitaria-preinscripcion'},
            # LHko lehentasunik ez (lanbide-familia → adarra): onarpen-notaren arabera bakarrik (DUM 2026-27 akordioa, 11. atala); egiaztatua 2026-12-02
            'fpPrio': False,
            'fpSrc': 'https://www.ucm.es/file/acuerdo-universidades-dum-26-27?ver=',
            'checked': '2026-12-01',
        },
        # (2) oharra: 2. atzerriko hizkuntza, frantsesa bakarrik → beste hizkuntzak 0
        'weights': {row: {**weights[wk], **({f'atzerri2~{l}': 0 for l in ('alemana', 'italiera', 'portugesa', 'ingelesa')}
                                             if '2' in notes.get(wk, []) and 'atzerri2' in weights[wk] else {})}
                    for wk, row in used.items()},
        'degrees': degs,
    }
    json.dump(pack, open(os.path.join(HERE, 'pack.json'), 'w'), ensure_ascii=False, indent=0)
    back = {v: k for k, v in used.items()}
    json.dump({d['key']: [d['cas'], back[d['w'][0]]] for d in degs}, open(os.path.join(HERE, 'lotura.json'), 'w'),
              ensure_ascii=False, indent=0)
    print(len(degs), 'gradu,', len(used), 'haztapen-errenkada,', len(fuzzy), 'gutxi gorabeherako lotura (ikus lotura.json)')


def reqs(u, name):
    out = []
    n = ascii_(name)
    if re.search(r'(educacion|magisterio de educacion|maestro (en|de) educacion) primaria', n):
        out.append(('Lehen Hezkuntza: sarbide-faseko Gaztelania ≥ 5, edo onarpen-nota ≥ 9.',
                    'Educación Primaria: Lengua Castellana de la fase de acceso ≥ 5, o nota de admisión ≥ 9.'))
    if u == 'URJC' and re.search(r'\(ingles\)|\(opcion ingles\)', n):
        out.append(('Ingelesez: proba espezifikoa (edo ingeles-ziurtagiria).', 'En inglés: prueba específica (o certificado de inglés).'))
    if u == 'URJC' and 'traduccion e interpretacion' in n:
        out.append(('Itzulpengintza eta Interpretazioa: proba espezifikoa.', 'Traducción e Interpretación: prueba específica.'))
    if u == 'UPM' and 'actividad fisica' in n:
        out.append(('Proba espezifikoa (UPM).', 'Prueba específica (UPM).'))
    if u == 'UCM' and 'sorbona' in n and 'derecho' in n:
        out.append(('Proba espezifikoa (Sorbona titulua).', 'Prueba específica (título con la Sorbona).'))
    if not out:
        return None
    return {'eus': ' '.join(a for a, _ in out), 'cas': ' '.join(b for _, b in out)}


if __name__ == '__main__':
    main()
