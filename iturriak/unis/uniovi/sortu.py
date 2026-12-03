#!/usr/bin/env python3
"""Oviedoko Unibertsitatearen paketea (Uniovi, Asturias) → pack.json.

Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py

Graduak: 2026/27ko "Notas de corte" orriko errenkadak, (1) zentro pribatu atxikiak kenduta (Padre Ossó: Magisteritza,
Gizarte Hezkuntza, Terapia Okupazionala; 2026tik JFJZ bigarren zentro bat). (2) = zentro publiko atxikia (Gijóngo
Erizaintza Fakultatea): barne, oharrarekin.
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))

# 2026/27ko plazak, "Nuevo Ingreso" zutabea (pdf/plazas_2026-27.pdf, Gobernu Kontseilua 2026-03-02 / 04-06), eskuz kopiatuak
PLACES = {
    'Administración y Dirección de Empresas': 250, 'Biología': 100, 'Biotecnología': 42, 'Ciencia e Ingeniería de Datos': 50,
    'Ciencias de la Actividad Física y del Deporte': 60, 'Comercio y Marketing': 186, 'Contabilidad y Finanzas': 95,
    'Criminología': 25, 'Derecho': 300, 'Economía': 115, 'Enfermería@Oviedo': 96, 'Enfermería@Gijón': 75,
    'Estudios Clásicos y Románicos': 23, 'Estudios Ingleses': 127, 'Filosofía': 48, 'Física': 55, 'Fisioterapia': 56,
    'Geografía y Ordenación del Territorio': 28, 'Geología': 47, 'Gestión y Administración Pública (online)': 35,
    'Historia': 97, 'Historia del Arte': 57, 'Historia y Ciencias de la Música': 38, 'Ingeniería Civil': 55,
    'Ingeniería de los Recursos Mineros y Energéticos': 35, 'Ingeniería de Organización Industrial': 50,
    'Ingeniería de Tecnologías Industriales': 130, 'Ingeniería de Tecnologías Mineras': 40, 'Ingeniería Eléctrica': 65,
    'Ingeniería Electrónica Industrial y Automática': 95, 'Ingeniería Geomática': 35,
    'Ingeniería en Tecnologías y Servicios de Telecomunicación': 95, 'Ingeniería Forestal y del Medio Natural': 55,
    'Ingeniería Informática del Software': 140, 'Ingeniería Informática en Tecnologías de la Información': 100,
    'Ingeniería Mecánica': 225, 'Ingeniería Química': 47, 'Ingeniería Química Industrial': 50,
    'Lengua Española y sus Literaturas': 77, 'Lenguas Modernas y sus Literaturas': 127, 'Logopedia': 28,
    'Maestro en Educación Infantil': 96, 'Maestro en Educación Primaria': 168, 'Marina': 30, 'Matemáticas': 45,
    'Medicina': 162, 'Náutica y Transporte Marítimo': 30, 'Odontología': 22, 'Pedagogía': 56, 'Psicología': 115,
    'Química': 87, 'Relaciones Laborales y Recursos Humanos': 85, 'Trabajo Social': 95, 'Turismo': 50,
    'Doble Grado en ADE y Derecho': 115, 'Doble Grado en Criminología y Derecho': 35,
    'Doble Grado en Ingeniería Civil e Ingeniería de los Recursos Mineros y Energéticos': 18,
    'Doble Grado en Ingeniería Informática del Software y Matemáticas': 9,
    'Doble Grado en Ingeniería en Tecnologías y Servicios de Telecomunicación y Ciencia e Ingeniería de Datos': 5,
    'Doble Grado en Ingeniería Informática en Tecnologías de la Información y Ciencia e Ingeniería de Datos': 5,
    'Doble Grado en Matemáticas y Física. Opción A (Predomina Matemáticas)': 29,
    'Doble Grado en Matemáticas y Física Opción B (Predomina Física)': 29,
    'Doble Grado en Infantil-Primaria': 20, 'Doble Grado en Primaria-Infantil': 20,
    'Doble Grado en Pedagogía y Educación Social': 40,
}
# ebaki-noten izena → haztapen-taulako izena (normalizatuta bat ez datozenak)
WNAME = {
    'Doble Grado en ADE y Derecho': 'Doble Grado en Administración y Dirección de Empresas y Derecho',
    'Doble Grado en Infantil-Primaria': 'Doble grado en Educación Infantil-Primaria',
    'Doble Grado en Primaria-Infantil': 'Doble grado en Educación Primaria-Infantil',
    'Doble Grado en Matemáticas y Física. Opción A (Predomina Matemáticas)': 'Doble Grado en Matemáticas y Física',
    'Doble Grado en Matemáticas y Física Opción B (Predomina Física)': 'Doble Grado en Matemáticas y Física',
}
# taulan ez dauden gradu bikoitzak (2026an berriak): osagaien haztapenen maximoa
COMBO = {'Doble Grado en Pedagogía y Educación Social': ['Pedagogía (Oviedo)', 'Educación Social (Oviedo) (1)']}
DISPLAY = {
    'Doble Grado en ADE y Derecho': 'ADE + Derecho',
    'Doble Grado en Criminología y Derecho': 'Criminología + Derecho',
    'Doble Grado en Ingeniería Civil e Ingeniería de los Recursos Mineros y Energéticos':
        'Ingeniería Civil + Ingeniería de los Recursos Mineros y Energéticos',
    'Doble Grado en Ingeniería Informática del Software y Matemáticas': 'Ingeniería Informática del Software + Matemáticas',
    'Doble Grado en Ingeniería en Tecnologías y Servicios de Telecomunicación y Ciencia e Ingeniería de Datos':
        'Ingeniería en Tecnologías y Servicios de Telecomunicación + Ciencia e Ingeniería de Datos',
    'Doble Grado en Ingeniería Informática en Tecnologías de la Información y Ciencia e Ingeniería de Datos':
        'Ingeniería Informática en Tecnologías de la Información + Ciencia e Ingeniería de Datos',
    'Doble Grado en Matemáticas y Física. Opción A (Predomina Matemáticas)': 'Matemáticas + Física (opción A, predomina Matemáticas)',
    'Doble Grado en Matemáticas y Física Opción B (Predomina Física)': 'Matemáticas + Física (opción B, predomina Física)',
    'Doble Grado en Infantil-Primaria': 'Maestro en Educación Infantil + Primaria',
    'Doble Grado en Primaria-Infantil': 'Maestro en Educación Primaria + Infantil',
    'Doble Grado en Pedagogía y Educación Social': 'Pedagogía + Educación Social',
}
LANGN = {'en': ('ingelesa', 'inglés'), 'fr': ('frantsesa', 'francés'), 'de': ('alemana', 'alemán')}


def l2w(h):
    """2. atzerriko hizkuntza hizkuntzaka: 'atzerri2' (= min(frantsesa, alemana)) ez bezalakoak → 'atzerri2~<hizkuntza>'.
    Italiera eta portugesa: `it_pt` (gelaxka hutsa = 0)."""
    w = dict(h['w'])
    gen = w.get('atzerri2', 0)
    l2 = (h.get('langs') or {}).get('2') or {'en': gen, 'fr': gen, 'de': gen}
    ip = h.get('it_pt') or {}
    vals = {'ingelesa': l2['en'], 'frantsesa': l2['fr'], 'alemana': l2['de'],
            'italiera': ip.get('LE2_it', 0), 'portugesa': ip.get('LE2_pt', 0)}
    w.update({f'atzerri2~{k}': v for k, v in vals.items() if v != gen})
    return w


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def norm(n):
    """urte guztietako izen-aldaerak bateratzeko gakoa"""
    s = plain(re.sub(r'\(\d\*?\)', ' ', n))
    s = s.replace('ingen.', 'ingenieria').replace('predominina', 'predomina').replace('opcion', ' ')
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\b(grado|en|de|la|los|del|y|e|doble)\b', ' ', s)
    return ' '.join(s.split())


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', plain(s)).strip('_')


def fmt(x):
    return ('%.1f' % x).replace('.', ',') if x else '—'


def main():
    E = json.load(open(os.path.join(HERE, 'ebakiak.json')))
    HZ = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    Hn = {norm(re.sub(r'\s*\((Oviedo|Gijón|Mieres)\)', '', h['name'])) + ('@' + m.group(1) if (m := re.search(r'\((Oviedo|Gijón|Mieres)\)', h['name'])) else ''): h
          for h in HZ if '(1)' not in h['name']}   # zentro pribatuen errenkadak ez (izen bera dute)
    Hfull = {h['name']: h for h in HZ}

    def hrow(name, town):
        k = norm(WNAME.get(name, name))
        for key in (k + '@' + town, k):
            if key in Hn:
                return Hn[key]
        cands = [v for kk, v in Hn.items() if kk.split('@')[0] == k]
        return cands[0] if len(cands) == 1 else None

    weights, wid, degrees, problems, used = {}, {}, [], [], set()

    def wrow(w):
        k = json.dumps(w, sort_keys=True)
        if k not in wid:
            wid[k] = f'R{len(wid) + 1}'
            weights[wid[k]] = w
        return wid[k]

    def private(n):
        return re.search(r'\(1\)', n) is not None

    years = {y: {} for y in E}
    for y, L in E.items():
        for r in L:
            if private(r['n']):
                continue
            key = norm(r['n']) + '@' + r['town']
            if key in years[y]:
                problems.append(f'{y}: bikoiztua {r["n"]}')
            years[y][key] = r
    for r in E['2026']:
        if private(r['n']):
            continue
        name = re.sub(r'\s*\(\d\*?\)\s*', ' ', r['n']).strip().replace('Grado en Grado en', 'Grado en')  # 2026ko akatsa
        town, key = r['town'], norm(r['n']) + '@' + r['town']
        if name in COMBO:
            ws = {}
            for part in COMBO[name]:
                for s, v in Hfull[part]['w'].items():
                    ws[s] = max(ws.get(s, 0), v)
            h = {'name': name, 'w': ws, 'langs': None}
        else:
            h = hrow(name, town)
        if not h:
            problems.append(f'haztapenik ez: {name} @{town} ({norm(WNAME.get(name, name))})')
            continue
        used.add(h['name'])
        hist = {}
        for y in sorted(years):
            x = years[y].get(key)
            if not x:
                continue
            jun, jul = x['jun'], x['jul']
            if jun > 5:
                hist[y] = {'p': None, 'c': jun, 'f': ''}
            elif jul and jul > 5:
                hist[y] = {'p': None, 'c': jul, 'f': 'E'}
            else:
                hist[y] = {'p': None, 'c': None, 'f': '*'}
        pk = name + '@' + town if name + '@' + town in PLACES else name
        if pk not in PLACES:
            problems.append(f'plazarik ez: {name}')
        hist['2026']['p'] = PLACES.get(pk)
        disp = DISPLAY.get(name, name)
        d = {'key': slug(disp + ('_' + town if name == 'Enfermería' else '')),
             'campus': {'eus': f'Uniovi · {town}', 'cas': f'Uniovi · {town}'},
             'eus': disp, 'cas': disp, 'w': [wrow(l2w(h))], 'h': hist}
        notes = []
        if re.search(r'\(2\)', r['n']):
            notes.append(('Zentro publiko atxikia (Gijóngo Erizaintza Fakultatea).', 'Centro adscrito público (Facultad de Enfermería de Gijón).'))
        if re.search(r'\((3|4)\*?\)', r['n']):
            notes.append(('Ibilbide elebiduna du (ingelesa).', 'Tiene itinerario bilingüe (inglés).'))
        if name in COMBO:
            notes.append(('Gradu bikoitz berria: haztapenak bi graduen taulen maximoa (gure estimazioa).',
                          'Doble grado nuevo: ponderaciones = máximo de las de los dos grados (estimación nuestra).'))
        lg = h.get('langs')
        if lg:
            part = lambda k, ln: ' · '.join(f'{LANGN[c][ln]} {fmt(lg[k][c])}' for c in ('en', 'fr', 'de'))
            notes.append((f'Uniovik hizkuntza bakoitza bere aldetik haztatzen du. 1. atzerriko hizkuntza: {part("1", 0)}. '
                          f'2. atzerriko hizkuntza: {part("2", 0)}. Simulagailuak aukeratzen duzun 2. hizkuntzaren balioa erabiltzen du.',
                          f'Uniovi pondera cada idioma por separado. 1.ª lengua extranjera: {part("1", 1)}. '
                          f'2.ª lengua extranjera: {part("2", 1)}. El simulador usa el valor del idioma que elijas como 2.ª lengua.'))
        if notes:
            d['note'] = {'eus': ' '.join(a for a, _ in notes), 'cas': ' '.join(b for _, b in notes)}
        degrees.append(d)
    keys = [d['key'] for d in degrees]
    problems += [f'gako bikoiztua {k}' for k in set(keys) if keys.count(k) > 1]
    if problems:
        sys.exit('\n'.join(problems))
    uni = {
        'code': 'uniovi',
        'short': {'eus': 'Asturias', 'cas': 'Asturias'},
        'pub': {'eus': 'Oviedoko Unibertsitateak', 'cas': 'la Universidad de Oviedo'},
        'name': {'eus': 'Oviedoko Unibertsitatea', 'cas': 'Universidad de Oviedo'},
        'comm': {'eus': 'Asturias', 'cas': 'Asturias'},
        # "un máximo de 6 estudios por orden de preferencia" (Procedimiento 2026-27, BOPA 2026-06-15)
        'max': 6,
        'src': {'cuts': 'https://www.uniovi.es/documents/39158/13774579/Notas+de+Corte.pdf/3e1a3cf9-26d3-9247-ac06-8ac786a5a93f',
                'weights': 'https://www.uniovi.es/documents/39158/11285156/D%C3%ADptico+Ponderaciones+PAU.pdf/b4c79df3-6fd2-215f-daad-0f776d5fa57b',
                'prein': 'https://www.uniovi.es/estudia/grados/sobrelosgrados/preinscripcionymatricula'},
        # LHko lehentasunik ez: Reglamento de admisión (Acuerdo 12-05-2017, BOPA 29-05-2017) 21. art.: LH tituludunak
        # lehen taldean EBAU/PAUkoekin, onarpen-notaren arabera; egiaztatua 2026-12-02
        'fpPrio': False,
        'fpSrc': 'https://miprincipado.asturias.es/bopa/2017/05/29/2017-05475.pdf',
        'checked': '2026-12-02',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')
    print('erabili gabeko haztapen-errenkadak:', sorted(set(Hfull) - used))
    for d in degrees:
        print(f"  {d['campus']['cas']:15} {d['cas'][:64]:64} " + ' '.join(
            f"{y[2:]}:{'*' if v['f'] == '*' else v['c']}{'E' if v['f'] == 'E' else ''}" for y, v in d['h'].items()) + f"  p={d['h']['2026']['p']}")


if __name__ == '__main__':
    main()
