#!/usr/bin/env python3
"""Kantabriako Unibertsitatearen paketea (UC) → pack.json.

Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py

Graduak: 2026/27ko ebaki-noten taula, zentro pribatu atxikiak kenduta (Fisioterapia, Logopedia, Estudios Hispánicos,
Gestión Hotelera y Turística: UCk berak "Centro Privado Adscrito" deitzen die). Ibilbide elebidunak (Ingeniería Civil,
Economía) gradu bereizi gisa: beren ebaki-nota eta plazak dituzte, oinarrizko graduaren haztapenekin.
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE = ('Fisioterapia', 'Logopedia', 'Estudios Hispánicos', 'Gestión Hotelera')
TYPO = {'Ingerniería': 'Ingeniería', 'Inernacionales': 'Internacionales', 'Negocios': 'Negocio'}
# urte zaharretako izenak (izen-aldaketa)
OLD = {'Grado en Ingeniería Marítima y Arquitectura Naval': ['Grado en Ingeniería Marítima']}
# ebaki-noten izena → haztapen-taulako izena (garbitu ondoren bat ez datozenak)
WNAME = {
    'Doble Grado en Magisterio en Educación Infantil y en Educación Primaria':
        'Doble Grado en Magisterio en Educación Infantil y Primaria',
    'Grado en Ingeniería Electrónica Industrial y Automática': 'Grado en Ingeniería en Electrónica Industrial y Automática',
    'Grado en Magisterio en Educación Infantil': 'Grado en Magisterio Educación Infantil',
}
DOUBLE = {
    'Doble Grado en Administración y Dirección de Empresas y Economía': 'Administración y Dirección de Empresas + Economía',
    'Doble Grado en Administración y Dirección de Empresas y Relaciones Laborales':
        'Administración y Dirección de Empresas + Relaciones Laborales',
    'Doble Grado en Derecho y Administración y Dirección de Empresas': 'Derecho + Administración y Dirección de Empresas',
    'Doble Grado en Física y Matemáticas': 'Física + Matemáticas',
    'Doble Grado en Ingeniería Civil y en Gestión de Proyectos Internacionales de Ingeniería Civil':
        'Ingeniería Civil + Gestión de Proyectos Internacionales de Ingeniería Civil',
    'Doble Grado en Magisterio en Educación Infantil y en Educación Primaria': 'Educación Infantil + Educación Primaria',
}
TORRELAVEGA = ('Recursos Mineros', 'Recursos Energéticos')   # Escuela Politécnica de Minas y Energía
B2 = ({'eus': 'Ibilbide elebiduna: ingelesa B2 egiaztatu behar da (fakultatearen esku-orria).',
       'cas': 'Itinerario bilingüe: hay que acreditar inglés B2 (folleto del centro).'})
NEW = {'Doble Grado en Ingeniería Civil y en Gestión de Proyectos Internacionales de Ingeniería Civil',
       'Grado en Gestión de Proyectos Internacionales de Ingeniería Civil',
       'Grado en Inteligencia de Negocio y Analítica de Datos'}


def fix(n):
    for a, b in TYPO.items():
        n = n.replace(a, b)
    return re.sub(r'\s*\(', ' (', re.sub(r'\s+', ' ', n)).strip()


def slug(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '_', s).strip('_')


def main():
    E = json.load(open(os.path.join(HERE, 'ebakiak.json')))
    H = {r['name']: r['w'] for r in json.load(open(os.path.join(HERE, 'haztapenak_2627.json')))}
    weights, wid, degrees, problems = {}, {}, [], []

    def wrow(w):
        k = json.dumps(w, sort_keys=True)
        if k not in wid:
            wid[k] = f'R{len(wid) + 1}'
            weights[wid[k]] = w
        return wid[k]

    byyear = {y: {fix(x['name']): x for x in L} for y, L in E.items()}
    for name, r26 in byyear['2026'].items():
        if any(p in name for p in PRIVATE):
            continue
        bil = '(Itinerario Bilingüe)' in name
        base = name.replace(' (Itinerario Bilingüe)', '')
        wn = WNAME.get(base, base)
        if wn not in H:
            problems.append(f'haztapenik ez: {name} → {wn}')
            continue
        h = {}
        for y in sorted(byyear):
            x = next((byyear[y][n] for n in [name] + OLD.get(name, []) if n in byyear[y]), None)
            if x:
                h[y] = {'p': None, 'c': x['c'], 'f': x['f']}
        h['2026']['p'] = r26['p']
        disp = DOUBLE.get(base) or re.sub(r'^Grado en ', '', base)
        if bil:
            disp += ' (itinerario bilingüe)'
        camp = 'Torrelavega' if any(t in name for t in TORRELAVEGA) else 'Santander'
        d = {'key': f'uc_{slug(disp)}', 'campus': {'eus': f'UC · {camp}', 'cas': f'UC · {camp}'},
             'eus': disp, 'cas': disp, 'w': [wrow(H[wn])], 'h': h}
        notes = []
        if bil:
            d['req'] = B2
            notes.append(('Plazak oinarrizko graduaren kupoaren barruan; haztapenak oinarrizko graduarenak.',
                          'Plazas incluidas en el cupo del grado base; ponderaciones del grado base.'))
        if name in OLD:
            notes.append(('2022-2023: "Grado en Ingeniería Marítima" (izen zaharra).',
                          '2022-2023: "Grado en Ingeniería Marítima" (nombre anterior).'))
        if base in NEW:
            notes.append(('Gradu berria 2026/27an.', 'Grado nuevo en 2026/27.'))
        if notes:
            d['note'] = {'eus': ' '.join(a for a, _ in notes), 'cas': ' '.join(b for _, b in notes)}
        degrees.append(d)
    keys = [d['key'] for d in degrees]
    problems += [f'gako bikoiztua {k}' for k in set(keys) if keys.count(k) > 1]
    if problems:
        sys.exit('\n'.join(problems))
    uni = {
        'code': 'uc',
        'short': {'eus': 'Kantabria', 'cas': 'Cantabria'},
        'pub': {'eus': 'Kantabriako Unibertsitateak', 'cas': 'la Universidad de Cantabria'},
        'name': {'eus': 'Kantabriako Unibertsitatea', 'cas': 'Universidad de Cantabria'},
        'comm': {'eus': 'Kantabria', 'cas': 'Cantabria'},
        # UCk ez du gehienezko kopururik argitaratzen (eskaera bakarra, lehentasun-ordenan) → tresnaren goiko muga
        'max': 30,
        'src': {'cuts': 'https://web.unican.es/admision/procedimiento-de-ingreso-en-estudios-de-grado/admision',
                'weights': 'https://web.unican.es/admision/Documents/Acceso/Estudios%20de%20Grado%20y%20Ponderaciones%202026-27.pdf',
                'prein': 'https://web.unican.es/admision/procedimiento-de-ingreso-en-estudios-de-grado/preinscripci%C3%B3n'},
        # LHko lehentasunik ez: deialdiaren lehentasuna eta gero onarpen-nota (Normativa de Grado, Título I, 2.4); egiaztatua 2026-12-02
        'fpPrio': False,
        'fpSrc': 'https://web.unican.es/estudiantesuc/Documents/Normativa%20y%20Legislaci%C3%B3n/Normativa%20Grado/Normativa%20por%20T%C3%ADtulos/NORMATIVA%20GRADO%20T%C3%8DTULO%2001.pdf',
        'checked': '2026-12-02',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    unused = sorted(set(H) - {WNAME.get(n.replace(' (Itinerario Bilingüe)', ''), n.replace(' (Itinerario Bilingüe)', ''))
                              for n in byyear['2026']})
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada; erabili gabeko errenkadak:', unused)
    for d in degrees:
        print(f"  {d['campus']['cas']:16} {d['cas'][:62]:62} " + ' '.join(
            f"{y[2:]}:{'*' if v['f'] == '*' else v['c']}{'E' if v['f'] == 'E' else ''}" for y, v in d['h'].items()))


if __name__ == '__main__':
    main()
