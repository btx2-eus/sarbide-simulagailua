#!/usr/bin/env python3
"""Galiziako unibertsitate publikoen paketea (CiUG: UDC, USC, UVigo; aurre-matrikula bakarra) → pack.json.

Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py

Graduak: 2026ko "Notas de corte" orriko 194 errenkadak (kupo orokorra). Gakoa = CiUGren 5 zifrako kodea
(2023tik egonkorra; 2022koak ×10). Plazak: 2026/27ko eskaintza (pdf/oferta_prazas_2026-27.pdf), kodearen bidez.
Haztapenak: gradu-izen orokorraren errenkada (hiru unibertsitateentzat berdina); izen laburtuak `WMAP`-en.
"""
import json, os, re, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
CAMPUS = {'1': ('UVigo', 'Ourense'), '2': ('UVigo', 'Pontevedra'), '3': ('UVigo', 'Vigo'),
          '4': ('USC', 'Santiago de Compostela'), '5': ('USC', 'Lugo'), '6': ('UDC', 'A Coruña'), '7': ('UDC', 'Ferrol')}
# kodea → haztapen-taulako errenkadaren zati bereizgarria (izen laburtuak edo desberdinak)
WMAP = {
    '10112': '=Enxeñaría Informática', '10152': '=Enxeñaría Aeroespacial',
    '11020': 'Empresas e o Grao en Der', '31010': 'Empresas e o Grao en Der', '61030': 'Empresas e o Grao en Der',
    '11030': 'Turismo e Xeografía', '11040': 'Empresas e Enxeñaría Inf', '11050': 'Agraria e Grao en Ciencias Ambientais',
    '11060': 'Agraria e Grao en Ciencia e Tecnoloxía', '11070': 'Informática e Grao en Intelixencia',
    '21010': 'Publicidade e Relacións Públicas e Comunicación',
    '30130': '=Enxeñaría de Tecnoloxías de Telecomunicación', '30131': '=Enxeñaría de Tecnoloxías de Telecomunicación',
    '30132': '=Enxeñaría de Tecnoloxías de Telecomunicación', '30140': 'Enxeñaría dos Recursos Mineiros',
    '30160': '=Enxeñaría Electrónica Industrial e Automática', '70040': '=Enxeñaría Electrónica Industrial e Automática',
    '30191': '=Enxeñaría en Tecnoloxías Industriais', '30192': '=Enxeñaría en Tecnoloxías Industriais',
    '30250': '=Tradución e Interpretación', '30260': '=Tradución e Interpretación', '30270': '=Tradución e Interpretación',
    '30302': 'Enxeñaría Biomédica (tamén', '30310': 'Filoloxía Aplicada Galega', '30320': 'Automoción con mención dual',
    '31020': 'PCEO Enxeñaría Biomédica e Enxeñaría en Electrónica', '31040': 'PCEO Enxeñaría Mecánica e Enxeñaría en Electrónica',
    '40200': '=Linguas e Literaturas Modernas', '41010': 'Comunicación Audiovisual e Xornalismo',
    '41030': 'Enx. Informática e Matemáticas', '41040': 'Matemáticas e Física', '41070': 'Farmacia e Óptica',
    '41080': 'Simultaneidade de Mestre en Educación Infantil', '51030': 'Simultaneidade de Mestre en Educación Infantil',
    '50100': '=Enxeñaría de Procesos Químicos Industriais', '51020': 'Agroaliment. e Enx. Forestal', '51040': 'Grao aberto USC',
    '60180': 'Español: Estudos', '60200': 'Galego e Portugués: Estudos', '60260': '=Tecnoloxía da Enxeñaría Civil',
    '60380': 'Creación Dixital', '61010': 'Química e Bioloxía', '61020': 'Ciencias Empresariais e Turismo',
    '61040': 'Español e Galego e Portugués', '61060': 'Inglés e Galego e Portugués',
    '61080': 'Informática e o Grao en Ciencia e Enxeñaría', '70050': 'Enxeñaría en Deseño Industrial',
    '70150': 'Xestión Dixital da Información', '71010': 'Enx. Mecánica e Enx. Naval',
}
# gradu bikoitzak ("simultaneidade", PCEO) eta graduak irekiak: izen erakusgarria
DISPLAY = {
    '11020': 'ADE + Dereito', '31010': 'ADE + Dereito', '61030': 'ADE + Dereito',
    '11030': 'Turismo + Xeografía e Historia', '11040': 'ADE + Enxeñaría Informática',
    '11050': 'Enxeñaría Agraria + Ciencias Ambientais', '11060': 'Enxeñaría Agraria + Ciencia e Tecnoloxía dos Alimentos',
    '11070': 'Enxeñaría Informática + Intelixencia Artificial', '21010': 'Comunicación Audiovisual + Publicidade e Relacións Públicas',
    '31020': 'Enxeñaría Biomédica + Enxeñaría en Electrónica Industrial e Automática',
    '31030': 'Enxeñaría Biomédica + Enxeñaría Mecánica',
    '31040': 'Enxeñaría Mecánica + Enxeñaría en Electrónica Industrial e Automática',
    '41010': 'Comunicación Audiovisual + Xornalismo', '41030': 'Enxeñaría Informática + Matemáticas',
    '41040': 'Matemáticas + Física', '41050': 'Química + Bioloxía', '41060': 'Química + Física',
    '41070': 'Farmacia + Óptica e Optometría', '41080': 'Mestre en Educación Infantil + Primaria',
    '51020': 'Enxeñaría Agrícola e Agroalimentaria + Enxeñaría Forestal e do Medio Natural',
    '51030': 'Mestre en Educación Infantil + Primaria', '51040': 'Grao aberto en Enxeñarías (USC)',
    '61010': 'Bioloxía + Química', '61020': 'Ciencias Empresariais + Turismo', '61040': 'Español + Galego e Portugués',
    '61050': 'Inglés + Español', '61060': 'Inglés + Galego e Portugués', '61070': 'Grao aberto en Ciencias Sociais e Xurídicas',
    '61080': 'Enxeñaría Informática + Ciencia e Enxeñaría de Datos', '71010': 'Enxeñaría Mecánica + Enxeñaría Naval e Oceánica',
    '71020': 'Grao aberto en Enxeñaría Industrial',
}
VARIANT = [(r'-\s*Presencial', 'presencial'), (r'-\s*(Virtual|Online)', 'en liña'), (r'Dual', 'dual'),
           (r'\s-\s*Inglés', 'en inglés'), (r'Meixoeiro', 'Meixoeiro'), (r'POVISA', 'Povisa'),
           (r'Español-Inglés', 'Español-Inglés'), (r'Español-Francés', 'Español-Francés'), (r'Galego-Inglés', 'Galego-Inglés')]
# plazen eskaintzako oharrak (pdf/oferta_prazas_2026-27.pdf): zentro atxikiak, "condicións económicas superiores", proba, eskakizunak
ADSC = {'10090', '20070', '30100', '50040', '60120'}
ADSC_SUP = {'30080', '30090', '30110', '40310', '40370', '50140', '60240'}
PROBA = {'20020', '60040'}
LANGREQ = {'10170', '70140', '70170'}


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def norm(n):
    s = re.sub(r'\(.*?\)', '', plain(n))
    s = re.sub(r'\s+[-–]\s+(presencial|virtual|online|dual|meixoeiro|povisa|ingles).*$', '', s)
    s = s.replace('cc ', 'ciencias ').replace('enxeneria', 'enxenaria')
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\b(grao|en|de|da|do|dos|das|e|o|a)\b', ' ', s)
    return ' '.join(s.split())


def places():
    t = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, 'pdf', 'oferta_prazas_2026-27.pdf'), '-'],
                       capture_output=True, text=True).stdout
    return {m.group(1): int(m.group(2)) for m in re.finditer(r'(?<!\d)([1-7]\d{4})\s+(\d{1,3})(?!\d|,)', t)}


def main():
    E = json.load(open(os.path.join(HERE, 'ebakiak.json')))
    HZ = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    P = places()
    Hn = {}
    for h in HZ:
        Hn.setdefault(norm(h['name']), []).append(h)

    def hrow(code, name):
        if code in WMAP:
            k = WMAP[code]
            c = [h for h in HZ if (h['name'] == k[1:] if k[0] == '=' else k in h['name'])]
        else:
            c = Hn.get(norm(name), [])
        return c[0] if len(c) == 1 else None

    weights, wid, degrees, problems, used = {}, {}, [], [], set()

    def wrow(w):
        k = json.dumps(w, sort_keys=True)
        if k not in wid:
            wid[k] = f'R{len(wid) + 1}'
            weights[wid[k]] = w
        return wid[k]

    for code, r in sorted(E['2026'].items()):
        h = hrow(code, r['n'])
        if not h:
            problems.append(f'haztapenik ez: {code} {r["n"]}')
            continue
        used.add(h['name'])
        uni, town = CAMPUS[code[0]]
        if code in DISPLAY:
            disp = DISPLAY[code]
        else:
            disp = re.sub(r'\s*\(tamén PCEOs\)|\s*con mención dual', '', h['name']).replace('Enxeñería', 'Enxeñaría')
            var = [v for p, v in VARIANT if re.search(p, r['n'])]
            if r['n'].startswith('PARS'):
                disp += ' (PARS: grao + mestrado)'
            elif var:
                disp += ' (' + ', '.join(var) + ')'
        hist = {}
        for y in sorted(E):
            x = E[y].get(code)
            if not x:
                continue
            if x['v'] > 5:
                hist[y] = {'p': None, 'c': x['v'], 'f': 'E' if x['kind'] == 'E' else ''}
            else:
                hist[y] = {'p': None, 'c': None, 'f': '*'}
        hist['2026']['p'] = P.get(code)
        if code not in P:
            problems.append(f'plazarik ez: {code}')
        d = {'key': code, 'campus': {'eus': f'{uni} · {town}', 'cas': f'{uni} · {town}'},
             'eus': disp, 'cas': disp, 'w': [wrow(h['w'])], 'h': hist}
        notes = []
        if code in ADSC:
            notes.append(('Zentro atxikia.', 'Centro adscrito.'))
        if code in ADSC_SUP:
            notes.append(('Zentro atxikia, matrikula-baldintza ekonomiko altuagoekin ("condicións económicas superiores").',
                          'Centro adscrito con condiciones económicas superiores (matrícula más cara).'))
        if code == '40370':
            notes.append(('Galiziako Ostalaritza Goi Zentroan (CSHG) ere matrikulatu behar da.',
                          'Hay que formalizar también la matrícula en el Centro Superior de Hostelería de Galicia (CSHG).'))
        if r['n'].startswith('PARS'):
            notes.append(('PARS: gradua eta masterra ibilbide jarraituan (plaza gutxi); haztapenak oinarrizko graduarenak.',
                          'PARS: grado y máster en recorrido sucesivo (pocas plazas); ponderaciones del grado de base.'))
        if 'aberto' in disp:
            notes.append(('Gradu irekia: lehen ikasturtea komuna da, eta gero gradua aukeratzen da.',
                          'Grado abierto: el primer curso es común y después se elige el grado.'))
        if notes:
            d['note'] = {'eus': ' '.join(a for a, _ in notes), 'cas': ' '.join(b for _, b in notes)}
        if code in PROBA:
            d['req'] = {'eus': 'Proba espezifikoa gainditu behar da (plazen eskaintza, CiUG).',
                        'cas': 'Hay que superar una prueba específica (oferta de plazas, CiUG).'}
        if code in LANGREQ:
            d['req'] = {'eus': 'Onarpen-baldintza espezifikoak ditu (atzerriko hizkuntza): ikus graduaren webgunea.',
                        'cas': 'Tiene requisitos de admisión específicos (lengua extranjera): ver la web del grado.'}
        degrees.append(d)
    if problems:
        sys.exit('\n'.join(problems))
    uni = {
        'code': 'ciug',
        'short': {'eus': 'Galizia', 'cas': 'Galicia'},
        'pub': {'eus': 'Galiziako Unibertsitateen arteko Batzordeak (CiUG)', 'cas': 'la Comisión Interuniversitaria de Galicia (CiUG)'},
        'name': {'eus': 'Galiziako unibertsitate publikoak (UDC, USC, UVigo; aurre-matrikula bakarra)',
                 'cas': 'Universidades públicas de Galicia (UDC, USC, UVigo; preinscripción única)'},
        'comm': {'eus': 'Galizia', 'cas': 'Galicia'},
        # "ata cinco ensinanzas universitarias diferentes, cun máximo de dez peticións no caso de ensinanzas ...
        # dispensada en máis dun centro" (Convocatoria preinscrición 2026, sétima base)
        'max': 10,
        'src': {'cuts': 'https://www.ciug.gal/link/ikGQdeoAhRyqWwqR',
                'weights': 'https://www.ciug.gal/link/rd6FHHnF3QTLFWxJ',
                'prein': 'https://www.ciug.gal/admision-sug'},
        # LHko lehentasunik ez: kupo orokorra onarpen-notaren arabera; Batxilergoa eta LH bide biak dituenak bat aukera dezake
        # (Convocatoria preinscrición 2026, 7. base, 2.a); egiaztatua 2026-12-02
        'fpPrio': False,
        'fpSrc': 'https://www.ciug.gal/link/MVWLAYijgV7WgwRp',
        'checked': '2026-12-02',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')
    print('erabili gabeko haztapen-errenkadak:', sorted({h['name'] for h in HZ} - used))
    for d in degrees:
        print(f"  {d['key']} {d['campus']['cas']:30} {d['cas'][:60]:60} " + ' '.join(
            f"{y[2:]}:{'*' if v['f'] == '*' else v['c']}{'E' if v['f'] == 'E' else ''}" for y, v in d['h'].items()) + f"  p={d['h']['2026']['p']}")


if __name__ == '__main__':
    main()
