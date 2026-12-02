#!/usr/bin/env python3
"""Valentziako unibertsitate publikoen paketea (pack.json): UA, UJI, UMH, UPV, UV, aurre-matrikula bakarra (GVA).

Sarrerak: ebakiak.json (irakurri.py), haztapenak_2027.json (haztapenak.py), pdf/oferta_*.pdf (plazak 2026).
Gako-kodea: GVAren aurre-matrikula kodea (urteetan egonkorra; izenak pixka bat aldatzen dira).
"""
import difflib, json, os, re, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = ['2022', '2023', '2024', '2025', '2026']
UNI_SHORT = {'UA': 'UA', 'UJI': 'UJI', 'UMH': 'UMH', 'UPV': 'UPV', 'UV': 'UV'}
TOWN = {'VALÈNCIA': 'València', 'SANT VICENT DEL RASPEIG': 'Sant Vicent del Raspeig', 'CASTELLON DE LA PLANA': 'Castelló de la Plana',
        'BURJASSOT': 'Burjassot', 'ELX': 'Elx', 'ALCOI': 'Alcoi', 'ORIHUELA': 'Orihuela', 'GANDIA': 'Gandia',
        "SANT JOAN D'ALACANT": "Sant Joan d'Alacant", 'ONTINYENT': 'Ontinyent', 'ELDA': 'Elda', 'ALTEA': 'Altea', 'ALACANT': 'Alacant'}

# Haztapen-errenkada (taulako izena, unibertsitate-zerrendarik gabe) izen automatikoak huts egiten duenean
ALIAS = {
    'Administración y Dirección de Empresas': 'Administración y Direccción Empresas',
    'Maestro en Educación Infantil': 'Maestro/a en Educación Infantil', 'Maestro o Maestra en Educación Infantil': 'Maestro/a en Educación Infantil',
    'Maestro en Educación Primaria': 'Maestro/a en Educación Primaria', 'Maestro o Maestra en Educación Primaria': 'Maestro/a en Educación Primaria',
    'Economía de la Empresa Internacional / Bachelor in International Business Economics': 'International Bussines Economics/Economía de la Empresa Internacional',
    "Estudios Ingleses / Bachelor's Degree in English Studies": 'Estudios Ingleses / Bachelor in English Studies',
    'Gestión Comercial y Marketing': 'Gestión Comercial y Márqueting',
    'Gestión, Tecnología y Moda (Bachelor in Fashion Management and Technology)': 'Gestión, Tecnología y Moda',
    'Conservación y Restauración de Bienes Culturales': 'Conservación y Restauración Bienes Culturales',
    'Ingeniería en Geomática y Topografía': 'Ingeniería Geomática y Topografía',
    'Inteligencia y Analítica de Negocios / BIA': 'Business Intelligence and Analytics / Inteligencia y Analítica de Negocios',
    'Negocios Internacionales\\ International Business': 'International Business / Negocios Internacionales',
    'Criminología (on-line)': 'Criminología',
}
# Gradu bikoitzak eta PARSak: zein errenkadatatik (bikoitzetan, ikasgai bakoitzeko haztapen altuena — taularen oharra)
COMBO = {
    '309': ['Derecho', 'Administración y Direccción Empresas'], '346': ['Derecho', 'Criminología'],
    '355': ['Derecho', 'Relaciones Internacionales'], '349': ['Ingeniería Informática', 'Administración y Direccción Empresas'],
    '341': ['Turismo', 'Administración y Direccción Empresas'], '358': ['Física', 'Matemáticas'],
    '440': ['Administración y Direccción Empresas', 'Derecho'], '443': ['Comunicación Audiovisual', 'Humanidades'],
    '444': ['Diseño y Desarrollo de Videojuegos', 'Comunicación Audiovisual'],
    '442': ['Maestro/a en Educación Infantil', 'Maestro/a en Educación Primaria'],
    '445': ['Ingeniería en Tecnologías Industriales'],
    '531': ['Ciencias Políticas y Gestión Pública', 'Administración y Direccción Empresas'],
    '532': ['Ciencias Políticas y Gestión Pública', 'Derecho'], '507': ['Comunicación Audiovisual', 'Periodismo'],
    '529': ['Derecho', 'Administración y Direccción Empresas'],
    '535': ['Ingeniería Agroalimentaria y Agroambiental', 'Ciencia y Tecnologia de los Alimentos'],
    '240': ['Administración y Direccción Empresas', 'Ingeniería de Tecnologías de Telecomunicación'],
    '243': ['Administración y Direccción Empresas', 'Ingeniería Informática'],
    '245': ['Administración y Direccción Empresas', 'Ingeniería Informática'],
    '254': ['Administración y Direccción Empresas', 'Ciencia y Tecnologia de los Alimentos'],
    '264': ['Administración y Direccción Empresas', 'Matemáticas'],
    '255': ['Biotecnología', 'Ingeniería Agroalimentaria y del Medio Rural'], '288': ['Biotecnología', 'Química'],
    '280': ['Ciencia de Datos', 'Ingeniería de Organización Industrial'],
    '286': ['Cièncias y Tecnologías del Mar', 'Ciencias Ambientales'],
    '260': ['Ingeniería Agroalimentaria y del Medio Rural', 'Ciencia y Tecnologia de los Alimentos'],
    '256': ['Ingeniería Civil', 'Matemáticas'], '251': ['Ingeniería Forestal y del Medio Natural', 'Ciencias Ambientales'],
    '252': ['Ingeniería Forestal y del Medio Natural', 'Ciencias Ambientales'],
    '265': ['Ingeniería Informática', 'Matemáticas'],
    '287': ['Ingeniería Química', 'Ingeniería de Tecnología y Diseño Textil'],
    '257': ['Ingeniería de Tecnologías de Telecomunicación', 'Matemáticas'],
    '247': ['Ingeniería de Tecnologías de Telecomunicación, Sonido e Imagen', 'Comunicación Audiovisual'],
    '279': ['Ingeniería Geomática y Topografía', 'Matemáticas'],
    '167': ['Administración y Direccción Empresas', 'Derecho'], '179': ['Comunicación Audiovisual', 'Periodismo'],
    '140': ['Derecho', 'Ciencias Políticas y de la Administración Pública'], '162': ['Derecho', 'Criminología'],
    '177': ['Derecho', 'Economía'], '183': ['Derecho', 'Relaciones Internacionales'],
    '166': ['Farmacia', 'Nutrición Humana y Dietética'], '175': ['Física', 'Matemáticas'], '176': ['Física', 'Química'],
    '822': ['Matemáticas', 'Ingeniería Informática'], '823': ['Matemáticas', 'Ingeniería Telemática'],
    '181': ['Arqueología', 'Historia'], '170': ['Turismo', 'Administración y Direccción Empresas'],
    '171': ['Sociología', 'Ciencias Políticas y de la Administración Pública'], '178': ['Química', 'Ingeniería Química'],
    '182': ['Nutrición Humana y Dietética', 'Ciencias de la Actividad Física y del Deporte'],
    # PARS (gradu + masterra): jatorrizko graduaren haztapenak (taularen oharra; GVA "Relación Grados-PARS 2026")
    '266': ['Ingeniería Aeroespacial'], '267': ['Ingeniería Agroalimentaria y del Medio Rural'],
    '268': ['Fundamentos de la Arquitectura'], '269': ['Ingeniería Civil'], '270': ['Ingeniería en Tecnologías Industriales'],
    '271': ['Ingeniería Informática'], '272': ['Ingeniería Geomática y Topografía'], '273': ['Ingeniería Química'],
    '274': ['Ingeniería Forestal y del Medio Natural'], '275': ['Ingeniería de Tecnologías de Telecomunicación'],
    '276': ['Ingeniería de Tecnologías de Telecomunicación, Sonido e Imagen'], '277': ['Arquitectura Técnica'],
}
SUFFIX = {   # GVAren zerrendan izen bera duten graduak bereizteko (eskaintzako PDFak / UMHren eta UVren eskaintza)
    '338': ('frantsesa', 'francés'), '339': ('alemana', 'alemán'), '340': ('ingelesa', 'inglés'),
    '343': ('online', 'on-line'), '508': ('aurrez aurre', 'presencial'), '528': ('erdi-presentziala', 'semipresencial'),
    '160': ('ingelesa', 'inglés'),
    '159': ('frantsesa edo alemana, 159 kodea', 'francés o alemán, código 159'),
    '161': ('frantsesa edo alemana, 161 kodea', 'francés o alemán, código 161'),
}
PLACES_FIX = {'411': (60, 'CASTELLON DE LA PLANA')}   # eskaintzako lerroan kodea falta da (UJI, Historia y Patrimonio)
REQ = {   # "Grados con condiciones especiales en la Preinscripción 2026" (euskal ikasleei eragiten dietenak)
    'B1': {'eus': 'Ingelesa B1 egiaztatu behar da aurre-matrikulan (ziurtagiri ofiziala).',
           'cas': 'Hay que acreditar inglés B1 en la preinscripción (certificado oficial).'},
    'B2': {'eus': 'Ingelesa B2 egiaztatzea ezinbestekotzat jotzen da (bestela, titulazio-batzordeak maila egiaztatzen du).',
           'cas': 'Se considera indispensable acreditar inglés B2 (si no, la comisión de titulación comprueba el nivel).'},
}
REQ_BY = {'355': 'B1', '352': 'B1', '174': 'B1', '177': 'B1', '183': 'B1', '441': 'B2'}
NOTES = {
    'pars': {'eus': 'PARS: gradua eta masterra jarraian (Programa Académico de Recorrido Sucesivo). Jatorrizko graduaren haztapenak.',
             'cas': 'PARS: grado y máster seguidos (Programa Académico de Recorrido Sucesivo). Ponderaciones del grado de origen.'},
    'elda': {'eus': 'Zentro atxiki publikoa (Eldako Lan Harremanen Unibertsitate Eskola, UA).',
             'cas': 'Centro adscrito público (Escuela Universitaria de Relaciones Laborales de Elda, UA).'},
    'semi': {'eus': 'Erdi-presentziala.', 'cas': 'Semipresencial.'},
    'tmi': {'eus': 'UVk B hizkuntza bakoitzeko kode bat du (frantsesa 25 plaza, alemana 25, ingelesa 50); GVAren zerrendek ez dute esaten 159 eta 161 kodeetatik zein den zein.',
            'cas': 'La UV tiene un código por lengua B (francés 25 plazas, alemán 25, inglés 50); las listas de la GVA no dicen cuál de los códigos 159 y 161 es cada una.'},
}


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-z0-9]+', ' ', ''.join(c for c in s if not unicodedata.combining(c))).strip()


def clean(name):
    name = re.sub(r'\s*-\s*(UV|UPV|UA|UMH|UJI)\s*$', '', name.strip())
    return re.sub(r'\s+', ' ', name)


def offers():
    out = {}
    for u in UNI_SHORT:
        t = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, 'pdf', f'oferta_{u}.pdf'), '-'],
                           capture_output=True, text=True, check=True).stdout
        for line in t.splitlines():
            m = re.match(r'^\s*(\d{3})\s+(.*?)\s{2,}(\d+)\s*$', line)
            if m:
                town = re.split(r'\s{2,}', m.group(2).strip())[-1]
                out[m.group(1)] = (int(m.group(3)), town)
    return out


def main():
    E = json.load(open(os.path.join(HERE, 'ebakiak.json')))
    W = json.load(open(os.path.join(HERE, 'haztapenak_2027.json')))
    OF = offers()
    rows = {}   # (norm base, uni) → izena ; norm base → izena
    base_of = {}
    for k, v in W.items():
        base = re.sub(r'\s*\((?:UA|UJI|UMH|UPV|UV)[^)]*\).*$', '', k).strip()
        base_of[norm(base)] = k
        for u in v['unis']:
            rows[(norm(base), u)] = k
    weights, rowid = {}, {}

    def wkey(names):
        tag = ' + '.join(names)
        if tag not in rowid:
            rid = f'R{len(rowid) + 1}'
            merged = {}
            for n in names:
                k = base_of.get(norm(n))
                if not k:
                    sys.exit(f'haztapen-errenkada ez dago: {n}')
                for s, x in W[k]['w'].items():
                    merged[s] = max(merged.get(s, 0), x)
            rowid[tag] = rid
            weights[rid] = dict(sorted(merged.items()))
        return rowid[tag]

    degrees, problems, fuzzy = [], [], []
    cur = E['2026']
    for code, v in sorted(cur.items(), key=lambda x: (x[1]['u'], clean(x[1]['n']))):
        if '(Privado)' in v['z'] or 'Beihang' in v['z']:
            continue   # zentro atxiki pribatuak; UPVren Txinako campusa (Hangzhou)
        full, u = clean(v['n']), v['u']
        name = re.sub(r'^Grado en ', '', full)
        name = re.sub(r'^Doble grado en ', 'Doble Grado en ', name)
        if code in COMBO:
            w = [wkey(COMBO[code])]
        else:
            b = ALIAS.get(name, name)
            k = rows.get((norm(b), u))
            if not k:
                cand = [x for (nb, uu), x in rows.items() if uu == u]
                best = difflib.get_close_matches(b, [re.sub(r'\s*\(.*$', '', c) for c in cand], n=1, cutoff=0.85)
                if best:
                    k = base_of[norm(best[0])]
                    fuzzy.append(f'{code} {u} {b} → {k}')
            if not k:
                problems.append(f'{code} {u} {name}')
                continue
            w = [wkey([re.sub(r'\s*\((?:UA|UJI|UMH|UPV|UV)[^)]*\).*$', '', k).strip()])]
        h = {}
        for y in YEARS:
            x = E[y].get(code)
            if not x:
                continue
            if x['k'] == '' and x['c'] == 5.0:
                h[y] = {'p': None, 'c': None, 'f': '*'}
            else:
                h[y] = {'p': None, 'c': x['c'], 'f': 'E' if x['k'] == 'Jul' else ''}
        p, town = OF.get(code) or PLACES_FIX.get(code) or (None, None)
        h['2026']['p'] = p
        place = TOWN.get(town, town) if town else None
        camp = f"{UNI_SHORT[u]} · {place}" if place else UNI_SHORT[u]
        eus = cas = name
        if code in SUFFIX:
            eus, cas = f'{name} ({SUFFIX[code][0]})', f'{name} ({SUFFIX[code][1]})'
        d = {'key': 'v' + code, 'campus': {'eus': camp, 'cas': camp}, 'eus': eus, 'cas': cas, 'w': w, 'h': h}
        if code in REQ_BY:
            d['req'] = REQ[REQ_BY[code]]
        note = None
        if name.startswith('PARS'):
            note = NOTES['pars']
        elif 'Adscrito publico' in v['z']:
            note = NOTES['elda']
        elif code in ('159', '161'):
            note = NOTES['tmi']
        last = E['2026_azkena'].get(code)
        if last and h['2026']['c'] is not None and last['c'] < h['2026']['c'] - 1e-9:
            lv = f"{last['c']:.3f}".replace('.', ',')
            extra = {'eus': f'Ebaki-notak 1. adjudikaziokoak dira (uztaila), Valentzian argitaratzen den erreferentzia. 2026an, azken adjudikazioan (urriaren 1a) {lv} izan zen.',
                     'cas': f'Las notas de corte son las de la 1.ª adjudicación (julio), la referencia que se publica en Valencia. En 2026, en la última adjudicación (1 de octubre) fue {lv}.'}
            note = {k: (note[k] + ' ' if note else '') + extra[k] for k in ('eus', 'cas')}
        if note:
            d['note'] = note
        degrees.append(d)
    if problems:
        sys.exit('haztapenik gabe:\n  ' + '\n  '.join(problems))
    uni = {
        'code': 'valencia',
        'short': {'eus': 'Valentzia', 'cas': 'C. Valenciana'},
        'pub': {'eus': 'Generalitat Valentzianak', 'cas': 'la Generalitat Valenciana'},
        'name': {'eus': 'Valentziako unibertsitate publikoak (aurre-matrikula bakarra)',
                 'cas': 'Universidades públicas valencianas (preinscripción única)'},
        'comm': {'eus': 'Valentziako Erkidegoa', 'cas': 'Comunitat Valenciana'},
        'max': 20,
        'src': {'cuts': 'https://universitats.gva.es/es/informes-i-notes-de-corte',
                'weights': 'https://universitats.gva.es/documents/389338055/389340585/PONDERACIONES+2027.pdf/4010dd93-75b0-655a-0b23-e8f28241eb75',
                'prein': 'https://universitats.gva.es/es/preinscripcio-universitaria'},
        # LHko lehentasunik ez (lanbide-familia → adarra): onarpen-notaren eta lehentasun-ordenaren arabera (GVA, Instrucciones de preinscripción 2026); egiaztatua 2026-12-02
        'fpPrio': False,
        'fpSrc': 'https://universitats.gva.es/documents/389338055/389340600/WEB+INSTRUCCIONES+PREINSCRIPCI%C3%93N+2026.pdf/c76a07ad-3d3d-6903-7df7-e7b96fd507f4',
        'checked': '2026-12-02',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    only26 = sum(1 for d in degrees if list(d['h']) == ['2026'])
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada; 2026 bakarrik:', only26)
    for f in fuzzy:
        print('  gutxi gorabeherako lotura:', f)


if __name__ == '__main__':
    main()
