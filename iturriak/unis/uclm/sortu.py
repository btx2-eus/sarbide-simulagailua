#!/usr/bin/env python3
"""Gaztela-Mantxako Unibertsitatearen paketea (UCLM) → pack.json.

Erabilera: python3 haztapenak.py && python3 sortu.py

ebakiak.txt: Power BI paneletik bildutako errenkadak (ikus README): urtea|campusa|Cod Plan|Admisión-Inicial|azken readmisioa|
readmisio-zenbakia[|izena (2026)]; balioak "8.810 - O" erara (O ohikoa, E ohiz kanpokoa, C batxilergo homologatua, S aldiberekotasuna).
Graduak: 2026/27ko plazen eskaintza (PLACES); panelean ez daudenak matrikula zuzenekoak dira ("*").
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SUF = {'AB': 'Albacete', 'CR': 'Ciudad Real', 'AL': 'Almadén', 'CU': 'Cuenca', 'TO': 'Toledo', 'TA': 'Talavera de la Reina'}
# 2026/27ko plazak (pdf/oferta_plazas_2026-27.pdf, Gobernu Kontseilua 2026-03-24), eskuz: campusa → {izen normalizatua: plazak}
PLACES = {
    'Albacete': {'ingenieria informatica': 150, 'ingenieria informatica administracion direccion empresas': 10, 'biotecnologia': 55,
                 'ingenieria agricola agroalimentaria': 50, 'ingenieria agricola agroalimentaria biotecnologia': 10,
                 'ingenieria forestal medio natural': 25, 'ingenieria electrica': 50, 'ingenieria electronica industrial automatica': 65,
                 'ingenieria mecanica': 70, 'derecho economia': 50, 'administracion direccion empresas': 140, 'economia': 75,
                 'criminologia': 70, 'derecho': 145, 'maestro educacion primaria maestro educacion infantil': 20,
                 'maestro educacion infantil': 80, 'maestro educacion primaria': 140, 'enfermeria': 125, 'farmacia': 120,
                 'humanidades estudios sociales': 35, 'medicina': 125, 'psicologia': 50, 'relaciones laborales desarrollo recursos humanos': 55},
    'Almadén': {'ingenieria electrica': 40, 'ingenieria mecanica': 40, 'ingenieria minera energetica': 25},
    'Ciudad Real': {'ingenieria informatica': 150, 'ingenieria informatica administracion direccion empresas': 10, 'enologia': 15,
                    'ingenieria agricola agroalimentaria': 60, 'ingenieria civil territorial': 45, 'matematicas': 55,
                    'ingenieria electrica': 40, 'ingenieria electronica industrial automatica': 40, 'ingenieria mecanica': 50,
                    'ciencia tecnologia alimentos': 45, 'ingenieria quimica': 45, 'ingenieria quimica administracion direccion empresas': 10,
                    'quimica': 100, 'derecho administracion direccion empresas': 25, 'administracion direccion empresas': 140,
                    'derecho': 145, 'relaciones laborales desarrollo recursos humanos': 85,
                    'maestro educacion primaria maestro educacion infantil': 20, 'maestro educacion infantil': 100,
                    'maestro educacion primaria': 150, 'enfermeria': 125, 'historia historia arte': 24,
                    'historia geografia desarrollo territorial sostenibilidad': 10, 'espanol lengua literatura': 40,
                    'estudios ingleses': 80, 'geografia desarrollo territorial sostenibilidad': 20, 'historia': 40,
                    'historia arte': 20, 'lenguas literaturas modernas frances ingles': 40, 'medicina': 75},
    'Cuenca': {'ingenieria biomedica': 40, 'ingenieria edificacion': 35, 'ingenieria tecnologias telecomunicacion': 35,
               'bellas artes': 110, 'educacion social': 60, 'humanidades historia cultural': 15,
               'administracion direccion empresas turismo': 15, 'derecho administracion direccion empresas': 15,
               'administracion direccion empresas': 50, 'derecho': 60, 'relaciones laborales desarrollo recursos humanos': 20,
               'turismo': 25, 'comunicacion audiovisual periodismo': 30, 'comunicacion audiovisual': 45, 'periodismo': 40,
               'maestro educacion primaria maestro educacion infantil': 20, 'maestro educacion infantil': 60,
               'maestro educacion primaria': 130, 'enfermeria': 125, 'trabajo social': 50},
    'Toledo': {'arquitectura': 60, 'ingenieria aeroespacial': 60, 'ingenieria electrica': 60,
               'ingenieria electronica industrial automatica': 60, 'bioquimica': 80, 'ciencias ambientales': 50, 'fisica': 50,
               'administracion direccion empresas estudios internacionales': 15, 'derecho administracion direccion empresas': 40,
               'derecho estudios internacionales': 15, 'administracion direccion empresas': 140, 'derecho': 150,
               'estudios internacionales': 45, 'ciencias actividad fisica deporte': 100, 'maestro educacion infantil': 70,
               'maestro educacion primaria': 135, 'enfermeria': 105, 'fisioterapia': 90, 'humanidades patrimonio': 45},
    'Talavera de la Reina': {'enfermeria podologia': 15, 'enfermeria': 60, 'logopedia': 65, 'podologia': 55, 'terapia ocupacional': 70,
                             'administracion direccion empresas': 60, 'educacion social': 40, 'ingenieria informatica': 60,
                             'ingenieria informatica administracion direccion empresas': 10, 'trabajo social': 40},
}
# haztapen-taulako izena (normalizatua) → plazen izena (normalizatua), bat ez datozenak
WALIAS = {'rrll desarrollo rrhh': 'relaciones laborales desarrollo recursos humanos',
          'ingenieria ingenieria minera energetica': 'ingenieria minera energetica',
          'cc actividad fisica deporte': 'ciencias actividad fisica deporte',
          'periodismo comunicacion audiovisual': 'comunicacion audiovisual periodismo'}
# Power BI izena (normalizatua) → plazen izena, bat ez datozenak
PALIAS = {'fundamentos arquitectura': 'arquitectura'}
# Power BI campusa → herria
PCAMPUS = {'Talavera': 'Talavera de la Reina'}
# 2026an agertzen ez diren kode zaharrak (aurreko urteetan) → plazen izena (gradu bera, kode-aldaketa edo matrikula zuzena)
OLDCODES = {('Albacete', '316'): 'economia', ('Albacete', '331'): 'medicina', ('Albacete', '376'): 'farmacia',
            ('Albacete', 'D001'): 'derecho economia', ('Albacete', 'D002'): None,  # D002 Economía-Derecho: 2022an bakarrik
            ('Ciudad Real', '332'): 'medicina',
            ('Ciudad Real', '345'): 'ingenieria civil territorial', ('Ciudad Real', '383'): 'ciencia tecnologia alimentos',
            ('Cuenca', '313'): 'trabajo social', ('Cuenca', '315'): 'ingenieria edificacion', ('Cuenca', '386'): 'bellas artes',
            ('Talavera', '309'): 'educacion social', ('Talavera', '312'): 'trabajo social',
            ('Talavera', 'D011'): 'enfermeria podologia', ('Toledo', '378'): 'arquitectura', ('Toledo', '427'): 'arquitectura'}
YEARS = ['2022', '2023', '2024', '2025', '2026']


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def norm(n):
    s = plain(re.sub(r'\s*\((AB|CR|AL|ALM|CU|TO|TA)\)\s*$', '', n))
    s = re.sub(r'^(doble )?grado (en |de )?', '', s)
    s = re.sub(r'\bade\b', 'administracion direccion empresas', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\b(en|de|del|la|las|los|y|e|el)\b', ' ', s)
    return ' '.join(s.split())


def val(s):
    """"8.810 - O" → (8.81, 'O'); hutsik → None"""
    m = re.match(r'\s*(\d+)[.,](\d+)\s*-\s*([A-Z])', s or '')
    return (float(m.group(1) + '.' + m.group(2)), m.group(3)) if m else None


L2N = {'en': 'ingelesa', 'fr': 'frantsesa', 'de': 'alemana', 'it': 'italiera', 'pt': 'portugesa'}


def main():
    rows = [l.split('|') for l in open(os.path.join(HERE, 'ebakiak.txt'), encoding='utf-8').read().splitlines()
            if l and not l.startswith('#')]
    HZ = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    Hn = {WALIAS.get(norm(h['name']), norm(h['name'])): h for h in HZ}
    # (herria, plazen izena) → {urtea: (ai, last)}, eta 2026ko Power BI izena
    data, pname = {}, {}
    for r in rows:
        y, campus, cod, ai, last, lastR = r[:6]
        town = PCAMPUS.get(campus, campus)
        if y == '2026':
            k = norm(r[6])
            k = PALIAS.get(k, k)
            pname[(town, k)] = r[6]
        else:
            if (campus, cod) in OLDCODES and OLDCODES[(campus, cod)] is None:
                continue
            k = OLDCODES.get((campus, cod))
            if not k:
                k = next((norm(x[6]) for x in rows if x[0] == '2026' and x[1] == campus and x[2] == cod), None)
                k = PALIAS.get(k, k)
            if not k:
                sys.exit(f'kode ezezaguna: {r}')
        data.setdefault((town, k), {})[y] = (ai, last)
    weights, wid, degrees, problems, used = {}, {}, [], [], set()

    def wrow(w):
        kk = json.dumps(w, sort_keys=True)
        if kk not in wid:
            wid[kk] = f'R{len(wid) + 1}'
            weights[wid[kk]] = w
        return wid[kk]

    for (town, k) in data:
        if town not in PLACES or k not in PLACES[town]:
            problems.append(f'Power BI-ko gradua plazetan ez: {town} / {k}')
    for town, P in PLACES.items():
        for k, places in P.items():
            h = Hn.get(k)
            if not h:
                problems.append(f'haztapenik ez: {town} / {k}')
                continue
            if town not in h['campus']:
                problems.append(f'haztapen-errenkadak ez du campusa: {town} / {k} {h["campus"]}')
            used.add(h['name'])
            D = data.get((town, k), {})
            first = min(D) if D else '2026'
            hist = {}
            for y in YEARS:
                if y < first:
                    continue
                if y not in D:       # zerrendan ez: matrikula zuzena (plaza libreak)
                    hist[y] = {'p': None, 'c': None, 'f': '*'}
                    continue
                v = val(D[y][1]) or val(D[y][0])
                c, kind = v
                if c > 5 and kind in 'OE':
                    hist[y] = {'p': None, 'c': c, 'f': 'E' if kind == 'E' else ''}
                else:                # C/S: deialdi arrunteko (eta ohiz kanpoko) guztiak onartu ziren
                    hist[y] = {'p': None, 'c': None, 'f': '*'}
            hist['2026']['p'] = places
            disp = re.sub(r'\s*\((AB|CR|AL|ALM|CU|TO|TA)\)\s*$', '', pname.get((town, k)) or h['name'])
            disp = re.sub(r'^Grado (en|de) ', '', disp)
            if disp.startswith('Doble Grado'):
                disp = re.sub(r'^Doble Grado (en )?', '', disp)
                disp = disp.replace('Maestro en Educación Primaria y Maestro en Educación Infantil',
                                    'Maestro en Educación Primaria-Maestro en Educación Infantil')
                disp = ' + '.join(p.strip() for p in re.split(r'-(?=[A-ZÁÉÍÓÚ])', disp))
                disp = disp.replace('ADE', 'Administración y Dirección de Empresas')
            elif ' - ' in disp:
                disp = ' + '.join(p.strip() for p in disp.split(' - '))
            disp = {'RRLL y Desarrollo de RRHH': 'Relaciones Laborales y Desarrollo de Recursos Humanos',
                    'Cc. de la Actividad Física y del Deporte': 'Ciencias de la Actividad Física y del Deporte',
                    'Ingeniería en Ingeniería Minera y Energética': 'Ingeniería Minera y Energética',
                    'Geografía , Desarrollo Territorial y Sostenibilidad': 'Geografía, Desarrollo Territorial y Sostenibilidad',
                    'Historia + Geografía, Desarrollo Territorial y Sostenibilidad': 'Historia + Geografía, Desarrollo Territorial y Sostenibilidad',
                    }.get(disp, disp)
            slug = '_'.join(w[:5] for w in k.split())[:40].rstrip('_')
            lg = h.get('langs')
            ww = dict(h['w'])
            if lg:  # 2. hizkuntza hizkuntzaka: 'atzerri2' (= min(frantsesa, alemana)) ez bezalakoak → 'atzerri2~<hizkuntza>'
                gen = ww.get('atzerri2', 0)
                ww.update({f'atzerri2~{L2N[c]}': v for c, v in lg.items() if v != gen})
            d = {'key': f"{plain(town)[:3]}_{slug}", 'campus': {'eus': f'UCLM · {town}', 'cas': f'UCLM · {town}'},
                 'eus': disp, 'cas': disp, 'w': [wrow(ww)], 'h': hist}
            notes = []
            if lg:
                nm = {'en': ('ingelesa', 'inglés'), 'fr': ('frantsesa', 'francés'), 'de': ('alemana', 'alemán'), 'it': ('italiera', 'italiano')}
                part = lambda i: ' · '.join(f"{nm[c][i]} {('%.1f' % lg[c]).replace('.', ',') if lg[c] else '—'}" for c in ('en', 'fr', 'de', 'it'))
                notes.append((f'2. atzerriko hizkuntza hizkuntzaren arabera haztatzen da: {part(0)}. Simulagailuak aukeratzen duzun hizkuntzaren balioa erabiltzen du.',
                              f'La 2.ª lengua extranjera pondera según el idioma: {part(1)}. El simulador usa el del idioma que elijas.'))
            if notes:
                d['note'] = {'eus': ' '.join(a for a, _ in notes), 'cas': ' '.join(b for _, b in notes)}
            degrees.append(d)
    keys = [d['key'] for d in degrees]
    problems += [f'gako bikoiztua {k}' for k in set(keys) if keys.count(k) > 1]
    if problems:
        sys.exit('\n'.join(problems))
    uni = {
        'code': 'uclm',
        'short': {'eus': 'Gaztela-Mantxa', 'cas': 'Castilla-La Mancha'},
        'pub': {'eus': 'UCLMk', 'cas': 'la UCLM'},
        'name': {'eus': 'Gaztela-Mantxako Unibertsitatea (UCLM)', 'cas': 'Universidad de Castilla-La Mancha (UCLM)'},
        'comm': {'eus': 'Gaztela-Mantxa', 'cas': 'Castilla-La Mancha'},
        # "relacionando los estudios en los que deseen ser admitidas por orden de preferencia, hasta un máximo de nueve opciones"
        # (Normativa de admisión a estudios universitarios oficiales de grado de la UCLM)
        'max': 9,
        'src': {'cuts': 'https://www.uclm.es/es/perfiles/preuniversitario/acceso/preinscripcion/ponderacionesynotascorte',
                'weights': 'https://www.uclm.es/-/media/Files/A04-Gestion-Academica/PDFEstudiantes/PDFEvAU/Parametros_ponderaciones_2027-28y2028-29.ashx?la=es',
                'prein': 'https://www.uclm.es/es/perfiles/preuniversitario/acceso/preinscripcion'},
        # LHko familia-lehentasunik ez: kupo orokorra onarpen-notaren arabera; berdinketan bakarrik, modalitate-ikasgaia edo
        # zikloa graduaren adar berekoa dutenek lehentasuna (Normativa de admisión UCLM); egiaztatua 2026-12-03
        'fpPrio': False,
        'fpSrc': 'https://laadministracionaldia.inap.es/noticia.asp?id=1165380',
        'checked': '2026-12-03',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')
    print('erabili gabeko haztapen-errenkadak:', sorted({h['name'] for h in HZ} - used))
    for d in degrees:
        print(f"  {d['key']:10} {d['campus']['cas']:28} {d['cas'][:58]:58} " + ' '.join(
            f"{y[2:]}:{'*' if v['f'] == '*' else v['c']}{'E' if v['f'] == 'E' else ''}" for y, v in d['h'].items()) + f"  p={d['h']['2026']['p']}")


if __name__ == '__main__':
    main()
