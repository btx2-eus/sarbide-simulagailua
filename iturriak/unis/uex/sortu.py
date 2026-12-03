#!/usr/bin/env python3
"""Extremadurako Unibertsitatearen paketea (UEx) → pack.json.

Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py

Graduak: 2026/27ko ebaki-noten orriko errenkadak (kodea = UExko titulazio-kodea, gakoa). Aurreko urteetan kode bera,
edo campus + izen normalizatua, edo `OLDCODES`.
Balioak (kupo orokorra): '#' → "*" (plaza libreak, 5,000); '9.999' → c; '[9.999]' → c eta f "E" (ohiko deialdian
plaza libreak, ohiz kanpokoan bete ziren); 'X' → plazarik ez kupo horretan.
Plazak: UExk ez du gradu bakoitzeko plaza-kopururik argitaratzen preinskripzio-orrian → p = None.
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TOWN = {'B': 'Badajoz', 'C': 'Cáceres', 'M': 'Mérida', 'P': 'Plasencia', 'A': 'Almendralejo'}
# 2026ko orrian campusik gabeko errenkadak
CAMPUS = {'1592': 'M', '0890': 'B'}
# izen erakusgarriak (2026ko orriko izena laburtua edo okerra denean)
DISPLAY = {
    '1592': 'Ingeniería Telemática en Telecomunicación + Ingeniería Informática en Tecnologías de la Información',
    '0890': 'Ingeniería en Tecnologías Industriales + Administración y Dirección de Empresas',
}
# 2026ko kodea → haztapen-taulako izena, izen normalizatuak bat ez datozenean
WMAP = {
    '1592': 'Doble Grado en: Ing. Telec -Telemática / Informática - Tecn. Inf.',
    '0890': 'Doble Grado en: ITI / ADE',
    '1198': 'Doble Grado en: A.D.E. / Rel. Labor. y Rec. Humanos',
    '0392': 'Doble Grado en: Derecho / A.D.E.',
    '1890': 'Doble Grado en: Ed. Primaria / Ed. Infantil',
    '1792': 'Doble Grado en: Periodismo / Comunic. Audiovisual',
    '0724': 'Grado en Ed. Primaria [Mod. Bilingüe Español-Inglés]',
    '0511': 'Grado en Ingeniería de las Explotaciones Agropec.',
    '1648': 'Grado en Ingeniería de Tecnologías deTelecomunicación',
    '1523': 'Grado en Ingeniería de Tecnologías deTelecomunicación',
    '0817': 'Grado en Ing. Electrónica y Automática [Rama Indus.]',
    '1512': 'Grado en Ing. en Diseño Industr. y Desarr. de Productos',
    '1813': 'Grado en Ingeniería Industrias Agrarias y Alimentarias',
    '0512': 'Grado en Ingeniería Industrias Agrarias y Alimentarias',
    '0445': 'Grado en Historia del Arte y Patrimonio Hist.-Artístico',
    '1647': 'Grado en Ingeniería Informática',
    '1524': 'Grado en Ingeniería Informática',
}
# 2026ko kodea → aurreko urteetako kodeak (kode-aldaketak)
OLDCODES = {'1199': ['1190'], '0392': ['0390'], '0218': ['0212'], '0445': ['0441'], '1710': ['1706']}


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def norm(n):
    s = plain(n)
    s = re.sub(r'^(doble )?grado (en:? )?', '', s)
    s = re.sub(r'a\.d\.e\.?', 'administracion direccion empresas', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\b(en|de|del|la|las|los|y|e|el)\b', ' ', s)
    return ' '.join(s.split())


def val(v):
    if v == '#':
        return {'p': None, 'c': None, 'f': '*'}
    m = re.fullmatch(r'(\[?)(\d+\.\d+)\]?', v)
    c = float(m.group(2))
    if c <= 5:
        return {'p': None, 'c': None, 'f': '*'}
    return {'p': None, 'c': c, 'f': 'E' if m.group(1) else ''}


def main():
    E = json.load(open(os.path.join(HERE, 'ebakiak.json')))
    HZ = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    Hn = {norm(h['name']): h for h in HZ}
    Hraw = {h['name']: h for h in HZ}
    byname = {y: {(d['campus'], norm(d['n'])): c for c, d in E[y].items()} for y in E}
    weights, wid, degrees, problems, used = {}, {}, [], [], set()

    def wrow(w):
        k = json.dumps(w, sort_keys=True)
        if k not in wid:
            wid[k] = f'R{len(wid) + 1}'
            weights[wid[k]] = w
        return wid[k]

    for code, d in sorted(E['2026'].items(), key=lambda x: (x[1]['campus'] or CAMPUS.get(x[0]), x[1]['n'])):
        camp = d['campus'] or CAMPUS.get(code)
        if not camp:
            problems.append(f'campusik ez: {code} {d["n"]}')
            continue
        h = Hraw.get(WMAP[code]) if code in WMAP else Hn.get(norm(d['n']))
        if not h:
            problems.append(f'haztapenik ez: {code} {d["n"]} ({norm(d["n"])})')
            continue
        used.add(h['name'])
        hist = {}
        for y in sorted(E):
            src = None
            for c in [code] + OLDCODES.get(code, []):
                if c in E[y]:
                    src = E[y][c]
                    break
            if not src:
                c = byname[y].get((camp, norm(d['n'])))
                src = E[y][c] if c else None
            if not src or src['v'] == 'X':
                continue
            hist[y] = val(src['v'])
        if '2026' not in hist:
            problems.append(f'2026 baliorik ez: {code}')
            continue
        disp = DISPLAY.get(code) or d['n']
        disp = re.sub(r'^Doble Grado en ', '', disp)
        disp = disp.replace('A.D.E.', 'Administración y Dirección de Empresas').replace('Relac. Laborales', 'Relaciones Laborales')
        disp = ' + '.join(p.strip() for p in disp.split(' / '))
        disp = re.sub(r'\[(Rama Industrial|Mod\. Bilingüe Español-Inglés)\]', r'(\1)', disp)
        town = TOWN[camp]
        deg = {'key': code, 'campus': {'eus': f'UEx · {town}', 'cas': f'UEx · {town}'}, 'eus': disp, 'cas': disp,
               'w': [wrow(h['w'])], 'h': hist}
        if code in ('1807', '1808', '1809', '1813', '1890'):
            deg['note'] = {'eus': 'Santa Ana Unibertsitate Zentroa (zentro atxikia, Almendralejo).',
                           'cas': 'Centro Universitario Santa Ana (centro adscrito, Almendralejo).'}
        degrees.append(deg)
    if problems:
        sys.exit('\n'.join(problems))
    uni = {
        'code': 'uex',
        'short': {'eus': 'Extremadura', 'cas': 'Extremadura'},
        'pub': {'eus': 'UExk', 'cas': 'la UEx'},
        'name': {'eus': 'Extremadurako Unibertsitatea (UEx)', 'cas': 'Universidad de Extremadura (UEx)'},
        'comm': {'eus': 'Extremadura', 'cas': 'Extremadura'},
        # "Se podrán seleccionar hasta 7 titulaciones" (Normas básicas de preinscripción 2026-27, 1. puntua)
        'max': 7,
        'src': {'cuts': 'https://alumnado.unex.es/wp-content/uploads/sites/51/2026/10/Notas-corte-2026-2027_DEF_20261007.pdf',
                'weights': 'https://alumnado.unex.es/wp-content/uploads/sites/51/2026/05/Cert_CG5_2026_10_1_tabla_ponde_2026-27-28_Tc.report.pdf',
                'prein': 'https://alumnado.unex.es/preinscripcion/'},
        # LHko familia-lehentasunik ez: "las plazas ofertadas para cada cupo se adjudicarán en función de la nota de admisión"
        # (Normativa de Admisión a Estudios de Grado de la UEx, 2026, 6.3 art.); egiaztatua 2026-12-03
        'fpPrio': False,
        'fpSrc': 'https://secgral.unex.es/wp-content/uploads/sites/29/2026/05/2026_NormativaAdmision_GRADO_UEx_DEF-1.pdf',
        'checked': '2026-12-03',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')
    print('erabili gabeko haztapen-errenkadak:', sorted({h['name'] for h in HZ} - used))
    for d in degrees:
        print(f"  {d['key']:5} {d['campus']['cas']:22} {d['cas'][:62]:62} " + ' '.join(
            f"{y[2:]}:{'*' if v['f'] == '*' else v['c']}{'E' if v['f'] == 'E' else ''}" for y, v in d['h'].items()))


if __name__ == '__main__':
    main()
