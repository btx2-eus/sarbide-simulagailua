#!/usr/bin/env python3
"""Murtziako barruti bakarraren paketea (UM + UPCT) → pack.json.

Erabilera: python3 lh_adarrak.py && python3 um_irakurri.py && python3 upct_irakurri.py && python3 haztapenak.py && python3 sortu.py

Graduak: `UM` eta `UPCT` tauletan eskuz (2026/27ko ebaki-noten kodeak; izena; campusa; haztapen-taulako izena;
SIUko izena 2022-2024rako; adarra(k); 2026/27ko plazak, R-683/2026 V. eranskina).
Balioak:
- UM (behin betiko nota, prozesuaren amaieran): ≤ 5 → "*"; "(S)" (bigarren epea: lehen epeko guztiak onartu ziren) →
  f "S"; "(NP)" bakarrik (LHko lehentasunik gabeko aukera: lehentasun "bat"eko guztiak onartu ziren) → f "P"; bestela c.
- UPCT ("lista 1", lehen esleipena; UPCTk ez du azken notarik argitaratzen): 5 → "*"; bestela c. Graduaren oharrean esanda.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# gakoa: (2026ko kodea edo gakoa, izena, campusa, haztapen-izena, SIU izena, adarrak, plazak 2026, aurreko kodeak)
UM = [
    ('231', 'Administración y Dirección de Empresas', 'Murcia', 'Administración y Dirección de Empresas', 'A.D.E.', [4], 360),
    ('209', 'Bellas Artes', 'Murcia', 'Bellas Artes', 'Bellas Artes', [1], 100),
    ('220', 'Biología', 'Murcia', 'Biología', 'Biología', [2], 90),
    ('218', 'Bioquímica', 'Murcia', 'Bioquímica', 'Bioquímica', [2], 80),
    ('200', 'Biotecnología', 'Murcia', 'Biotecnología', 'Biotecnología', [2], 60),
    ('239', 'Ciencias de la Actividad Física y del Deporte', 'San Javier', 'CC. de la Actividad Física y del Deporte', 'Ciencias de la Actividad Física y del Deporte', [4], 95),
    ('265', 'Ciencias Políticas, Gobierno y Administración Pública', 'Murcia', 'Ciencia Política, Gobierno y Administración Pública', 'Ciencias Políticas, Gobierno y Administración Publica', [4], 60),
    ('278', 'Ciencia e Ingeniería de Datos', 'Murcia', 'Ciencias e Ingeniería de Datos', 'Ciencia e Ingeniería de Datos', [5], 40),
    ('217', 'Ciencia y Tecnología de los Alimentos', 'Murcia', 'Ciencia y Tecnología de los Alimentos', 'Ciencia y Tecnología de los Alimentos', [2], 60),
    ('272', 'Ciencia y Tecnología Geográficas', 'Murcia', 'Ciencia y Tecnología Geográficas', 'Ciencia y Tecnología Geográfica', [1], 40),
    ('219', 'Ciencias Ambientales', 'Murcia', 'Ciencias Ambientales', 'Ciencias Ambientales', [2], 60),
    ('201', 'Comunicación Audiovisual', 'Murcia', 'Comunicación Audiovisual', 'Comunicación Audiovisual', [4], 60),
    ('222', 'Criminología', 'Murcia', 'Criminología', 'Criminología', [4], 55),
    ('230', 'Derecho', 'Murcia', 'Derecho', 'Derecho', [4], 370),
    ('229', 'Economía', 'Murcia', 'Economía', 'Economía', [4], 140),
    ('223', 'Educación Infantil', 'Murcia', 'Educación Infantil', 'Educación Infantil', [4], 140),
    ('242', 'Educación Infantil (ISEN)', 'Cartagena', 'Educación Infantil', 'Educación Infantil ISEN', [4], 80),
    ('206', 'Educación Primaria', 'Murcia', 'Educación Primaria', 'Educación Primaria', [4], 280),
    ('255', 'Educación Primaria (ISEN)', 'Cartagena', 'Educación Primaria', 'Educación Primaria ISEN', [4], 100),
    ('225', 'Educación Social', 'Murcia', 'Educación Social', 'Educación Social', [4], 140),
    ('238', 'Enfermería', 'Cartagena', 'Enfermería', 'Enfermería Cartagena', [3], 50),
    ('253', 'Enfermería', 'Lorca', 'Enfermería', 'Enfermería Lorca', [3], 70),
    ('237', 'Enfermería', 'Murcia', 'Enfermería', 'Enfermería Murcia', [3], 180),
    ('277', 'Estudios de Comunicación y Medios / Bachelor in Communication and Media Studies', 'Murcia', 'Estudios de Comunicación y Medios',
     'Estudios de Comuniación y Medios Bachelor Communication and Media Studios', [4], 30),
    ('243', 'Estudios Franceses', 'Murcia', 'Estudios Franceses', 'Estudios Franceses', [1], 60),
    ('213', 'Estudios Ingleses', 'Murcia', 'Estudios Ingleses', 'Estudios Ingleses', [1], 160),
    ('245', 'Farmacia', 'Murcia', 'Farmacia', 'Farmacia', [3], 60),
    ('216', 'Filología Clásica', 'Murcia', 'Filología Clásica', 'Filología Clásica', [1], 60),
    ('212', 'Filosofía', 'Murcia', 'Filosofía', 'Filosofía', [1], 60),
    ('233', 'Física', 'Murcia', 'Física', 'Física', [2], 70),
    ('240', 'Fisioterapia', 'Murcia', 'Fisioterapia', 'Fisioterapia', [3], 80),
    ('271', 'Gestión de Información y Contenidos Digitales', 'Murcia', 'Gestión de Información y Contenidos Digitales', 'Gestión de Información y Contenidos Digitales', [4], 60),
    ('211', 'Historia', 'Murcia', 'Historia', 'Historia', [1], 140),
    ('208', 'Historia del Arte', 'Murcia', 'Hª del Arte', 'Historia del Arte', [1], 80),
    ('221', 'Ingeniería Informática', 'Murcia', 'Ingeniería Informática', 'Ingeniería Informática', [5], 240),
    ('246', 'Ingeniería Química', 'Murcia', 'Ingeniería Química', 'Ingeniería Química', [5], 65),
    ('207', 'Lengua y Literatura Españolas', 'Murcia', 'Lengua y Literatura Españolas', 'Lengua y Literatura Española', [1], 80),
    ('204', 'Logopedia', 'Murcia', 'Logopedia', 'Logopedia', [3], 100),
    ('252', 'Marketing', 'Murcia', 'Marketing', 'Marketing', [4], 70),
    ('214', 'Matemáticas', 'Murcia', 'Matemáticas', 'Matemáticas', [2], 70),
    ('250', 'Medicina', 'Murcia', 'Medicina', 'Medicina', [3], 220),
    ('256', 'Nutrición Humana y Dietética', 'Lorca', 'Nutrición Humana y Dietética', 'Nutrición Humana y Dietética', [3], 60),
    ('202', 'Odontología', 'Murcia', 'Odontología', 'Odontología', [3], 45),
    ('205', 'Óptica y Optometría', 'Murcia', 'Óptica y Optometría', 'Óptica y Optometría', [3], 70),
    ('232', 'Pedagogía', 'Murcia', 'Pedagogía', 'Pedagogía', [4], 80),
    ('236', 'Periodismo', 'Murcia', 'Periodismo', 'Periodismo', [4], 60),
    ('203', 'Psicología', 'Murcia', 'Psicología', 'Psicología', [3], 202),
    ('227', 'Publicidad y Relaciones Públicas', 'Murcia', 'Publicidad y Relaciones Públicas', 'Publicidad y Relaciones Públicas', [4], 60),
    ('215', 'Química', 'Murcia', 'Química', 'Química', [2], 60),
    ('261', 'Relaciones Internacionales', 'Murcia', 'Relaciones Internacionales', 'Relaciones Internacionales', [4], 240),
    ('234', 'Relaciones Laborales y Recursos Humanos', 'Murcia', 'Relaciones Laborales y RRHH', 'Relaciones Laborales y RRHH', [4], 160),
    ('260', 'Seguridad (ISEN)', 'Cartagena', 'Seguridad', 'Seguridad ISEN', [4], 115),
    ('259', 'Sociología', 'Murcia', 'Sociología', 'Sociología', [4], 70),
    ('276', 'Terapia Ocupacional', 'Murcia', 'Terapia ocupacional', 'Terapia Ocupacional', [3], 40),
    ('226', 'Trabajo Social', 'Murcia', 'Trabajo Social', 'Trabajo Social', [4], 150),
    ('262_en', 'Traducción e Interpretación (Lengua B: Inglés)', 'Murcia', 'Traducción e Interpretación', 'Traducción e Interpretación (I)', [1], 75),
    ('262_fr', 'Traducción e Interpretación (Lengua B: Francés)', 'Murcia', 'Traducción e Interpretación', 'Traducción e Interpretación (F)', [1], 35),
    ('247', 'Turismo', 'Murcia', 'Turismo', 'Turismo', [4], 100),
    ('241', 'Veterinaria', 'Murcia', 'Veterinaria', 'Veterinaria', [3], 90),
    ('249', 'Administración y Dirección de Empresas + Derecho', 'Murcia', 'DTIE ADE+Derecho', 'DTIE ADE y Derecho', [4], 90),
    ('279', 'Ciencias de la Actividad Física y del Deporte + Nutrición Humana y Dietética', 'San Javier', 'DTIE CC. Act. Física y del Deporte + Nutr. Hum. y Dietética', 'DTIE CAFD y Nutrición Humana y Dietética', [3, 4], 20),
    ('286', 'Criminología + Seguridad', 'Murcia', 'DTIE Criminología + Seguridad', 'DTIE Criminología y Seguridad', [4], 25, ['264']),
    ('280', 'Educación Infantil + Educación Primaria', 'Murcia', 'DTIE Educación Infantil + Educación Primaria', 'DTIE Educación Infantil y Educación Primaria', [4], 70, ['263']),
    ('281', 'Educación Infantil + Educación Primaria (ISEN)', 'Cartagena', 'DTIE Educación Infantil + Educación Primaria', 'DTIE Educación Infantil y Educación Primaria ISEN', [4], 40, ['269']),
    ('282', 'Educación Primaria + Ciencias de la Actividad Física y del Deporte', 'Murcia', 'DTIE Educ. Primaria + CC. Actividad Física y del Deporte', 'DTIE Educación Primariay CAFD', [4], 70, ['273']),
    ('284', 'Matemáticas + Ingeniería Informática', 'Murcia', 'DTIE Matemáticas + Ingeniería Informática', 'DTIE Matemáticas e Ingeniería Informática', [2, 5], 40, ['270']),
    ('283', 'Matemáticas + Física', 'Murcia', 'DTIE Matemáticas + Física', 'DTIE Matemáticas y Física', [2], 20, ['274']),
    ('267', 'Química + Ingeniería Química', 'Murcia', 'DTIE Ingeniería Química + Química', 'DTIE Química e Ingeniería Química', [2, 5], 20),
]
# UPCT: (kodea, izena, haztapen-izena, adarrak, plazak 2026)
UPCT = [
    ('510', 'Administración y Dirección de Empresas', 'Administración y Dirección de Empresas', [4], 180),
    ('520', 'Turismo', 'Turismo', [4], 30),
    ('592', 'Administración y Dirección de Empresas + Turismo', 'DTIE Administración y Dirección de Empresas y Turismo', [4], 20),
    ('513', 'Arquitectura Naval e Ingeniería de Sistemas Marinos', 'Arquitectura Naval e Ingeniería de Sistemas Marinos', [5], 50),
    ('525', 'Ciencia e Ingeniería de Datos', 'Ciencia e Ingeniería de Datos', [5], 40),
    ('521', 'Diseño Industrial y Desarrollo de Producto', 'Diseño industrial y Desarrollo de Producto', [5], 25),
    ('519', 'Fundamentos de Arquitectura', 'Fundamentos de Arquitectura', [5], 75),
    ('518', 'Ingeniería Agroalimentaria y de Sistemas Biológicos', 'Ingeniería Agroalimentaria y de Sistemas Biológicos', [5], 60),
    ('524', 'Ingeniería Biomédica', 'Ingeniería Biomédica', [5], 25),
    ('516', 'Ingeniería Civil', 'Ingeniería Civil', [5], 60),
    ('502', 'Ingeniería de Edificación', 'Ingeniería de Edificación', [5], 40),
    ('517', 'Ingeniería de Recursos Minerales y Energía', 'Ingeniería de Recursos Minerales', [5], 45),
    ('506', 'Ingeniería Eléctrica', 'Ingeniería Eléctrica', [5], 50),
    ('507', 'Ingeniería Electrónica Industrial y Automática', 'Ingeniería Electrónica Industrial y Automática', [5], 75),
    ('504', 'Ingeniería en Sistemas de Telecomunicación', 'Ingeniería de Sistemas de Telecomunicación', [5], 50),
    ('512', 'Ingeniería en Tecnologías Industriales', 'Ingeniería en Tecnologías Industriales', [5], 60),
    ('508', 'Ingeniería Mecánica', 'Ingeniería Mecánica', [5], 100),
    ('509', 'Ingeniería Química Industrial', 'Ingeniería Química Industrial', [5], 50),
    ('505', 'Ingeniería Telemática', 'Ingeniería Telemática', [5], 50),
    ('590', 'Ingeniería Mecánica + Diseño Industrial y Desarrollo de Producto', 'DTIE Ing. Mecánica -Diseño industrial y Desarr. de Producto', [5], 15),
    ('591', 'Ingeniería Biomédica + Ingeniería Electrónica Industrial y Automática', 'DTIE Ing. Electrónica Industrial y Automática -Ing. Biomédica', [5], 15),
    # PARS: "tendrán los mismos parámetros de ponderación que su grado de referencia"
    ('570', 'Programa de Ingeniero/a de Caminos, Canales y Puertos (PARS)', 'Ingeniería Civil', [5], 15),
    ('571', 'Programa de Ingeniero/a Industrial (PARS)', 'Ingeniería en Tecnologías Industriales', [5], 20),
]
# UPCT 2023/24: taulak koderik gabe → izen-hasiera
UPCT_2023 = {'590': 'Programa Conjunto de Estudios Oficiales de Grado de Ingeniería Mecánica',
             '591': 'Programa Conjunto de Estudios Oficiales de Grado en Ingeniería Biomédica'}
# LHko lehentasunaren salbuespena: Ganadería y Asistencia en Sanidad Animal (765) → Veterinaria, lehentasun "bat"
FP_C = {'241': ['765']}
NOTE_UPCT = {'eus': 'UPCT: lehen esleipeneko ebaki-notak (uztaileko "lista 1"); UPCTk ez du azken notarik argitaratzen, eta '
                    'azkena baxuagoa izan ohi da (adib. Ingeniería Civil 2024: 8,790 lehen zerrendan, 5,867 bigarrenean).',
             'cas': 'UPCT: notas de corte de la primera adjudicación ("lista 1" de julio); la UPCT no publica la nota final, que '
                    'suele ser más baja (p. ej., Ingeniería Civil 2024: 8,790 en la primera lista y 5,867 en la segunda).'}
NOTES = {
    '277': {'eus': 'Ingeleseko B2 maila egiaztatu behar da (ACLES edo CRUE ziurtagiria; R-683/2026, VII. eranskina).',
            'cas': 'Se exige acreditar el nivel B2 de inglés (acreditaciones ACLES o CRUE; R-683/2026, anexo VII).'},
    '242': {'eus': 'ISEN Unibertsitate Zentroa (UMri atxikia, Cartagena).', 'cas': 'Centro Universitario ISEN (adscrito a la UM, Cartagena).'},
}
for k in ('255', '260', '281'):
    NOTES[k] = NOTES['242']


def val_um(v):
    m = re.fullmatch(r'(\d{1,2}(?:,\d{1,3})?)((?:\((?:NP|S|J|P3|OD|s)\))*)', v)
    if not m:
        return None
    c, fl = float(m.group(1).replace(',', '.')), m.group(2).upper()
    if c > 14:
        return None
    if c <= 5:
        return {'p': None, 'c': None, 'f': '*'}
    return {'p': None, 'c': c, 'f': 'S' if '(S)' in fl else 'P' if '(NP)' in fl else ''}


def main():
    E = json.load(open(os.path.join(HERE, 'um_ebakiak.json')))
    U = json.load(open(os.path.join(HERE, 'upct_ebakiak.json')))
    HZ = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    LH = json.load(open(os.path.join(HERE, 'lh_adarrak.json')))
    weights, wid, degrees, problems, bad = {}, {}, [], [], []

    def wrow(w):
        k = json.dumps(w, sort_keys=True)
        if k not in wid:
            wid[k] = f'R{len(wid) + 1}'
            weights[wid[k]] = w
        return wid[k]

    hum = {h['name']: h['w'] for h in HZ['um']}
    hup = {h['name']: h['w'] for h in HZ['upct']}
    for row in UM:
        key, name, town, wname, siu, rama, places = row[:7]
        old = row[7] if len(row) > 7 else []
        if wname not in hum:
            problems.append(f'UM haztapenik ez: {key} {wname}')
            continue
        hist = {}
        for y in ('2022', '2023', '2024'):
            if siu in E[y]:
                v = val_um(E[y][siu]['v'])
                if v:
                    hist[y] = v
                else:
                    bad.append(f'{key} {y} {E[y][siu]["v"]!r} (baztertua)')
        for y in ('2025', '2026'):
            for c in [key] + old:
                if c in E[y]:
                    hist[y] = val_um(E[y][c]['v'])
                    break
        if '2026' not in hist:
            problems.append(f'UM 2026 baliorik ez: {key}')
            continue
        hist['2026']['p'] = places
        deg = {'key': f'um_{key}', 'campus': {'eus': f'UM · {town}', 'cas': f'UM · {town}'}, 'eus': name, 'cas': name,
               'w': [wrow(hum[wname])], 'rama': rama, 'h': dict(sorted(hist.items()))}
        if key in FP_C:
            deg['fpC'] = FP_C[key]
        if key in NOTES:
            deg['note'] = NOTES[key]
        degrees.append(deg)
    for key, name, wname, rama, places in UPCT:
        if wname not in hup:
            problems.append(f'UPCT haztapenik ez: {key} {wname}')
            continue
        hist = {}
        for y, D in U.items():
            src = next((d for d in D.values() if d['code'] == key), None)
            if not src and y == '2023':  # 2023/24ko taulak koderik ez: 2024/25eko izena, izen erakusgarria edo UPCT_2023
                n24 = next((nn for nn, d in U['2024'].items() if d['code'] == key), None)
                src = D.get(n24) or D.get('Grado en ' + name) or next(
                    (d for nn, d in D.items() if key in UPCT_2023 and nn.startswith(UPCT_2023[key])), None)
            if src:
                c = src['v']
                hist[y] = {'p': None, 'c': None, 'f': '*'} if c <= 5 else {'p': None, 'c': c, 'f': ''}
        if '2026' not in hist:
            problems.append(f'UPCT 2026 baliorik ez: {key}')
            continue
        hist['2026']['p'] = places
        degrees.append({'key': f'upct_{key}', 'campus': {'eus': 'UPCT · Cartagena', 'cas': 'UPCT · Cartagena'}, 'eus': name, 'cas': name,
                        'w': [wrow(hup[wname])], 'rama': rama, 'h': dict(sorted(hist.items())), 'note': NOTE_UPCT})
    if problems:
        sys.exit('\n'.join(problems))
    # LHko adarrak: EHUren taulatik (zikloak.json) aldentzen direnak bakarrik
    Z = {str(z['code']): sorted(z['r']) for z in json.load(open(os.path.join(HERE, '..', '..', 'fp', 'zikloak.json')))}
    fpR = dict(sorted(LH.items()))
    assert all(Z.get(c) != r for c, r in fpR.items())
    uni = {
        'code': 'murcia',
        'short': {'eus': 'Murtzia', 'cas': 'Murcia'},
        'pub': {'eus': 'Murtziako unibertsitate publikoek', 'cas': 'las universidades públicas de Murcia'},
        'name': {'eus': 'Murtziako unibertsitate publikoak (barruti bakarra: UM eta UPCT)',
                 'cas': 'Universidades públicas de la Región de Murcia (distrito único: UM y UPCT)'},
        'comm': {'eus': 'Murtzia', 'cas': 'Región de Murcia'},
        # "podrán incluir en la misma hasta seis titulaciones por orden de preferencia" (DURM akordioa; R-683/2026)
        'max': 6,
        'src': {'cuts': 'https://www.um.es/web/estudios/admision/notas-de-corte',
                'weights': 'https://www.um.es/web/estudios/utilidades/ponderaciones',
                'prein': 'https://www.um.es/web/estudios/admision/preinscripcion-grado'},
        # LHko lehentasuna: "Tendrán preferencia 'uno' quienes dispongan de título o títulos adscritos a la rama de
        # conocimiento de los grados que deseen cursar" (R-683/2026, 5.2 a); UM eta UPCTren jarraibide bateratuak)
        'fpPrio': True,
        'fpSrc': 'https://www.um.es/documents/d/estudios/adscripcion-de-familias-profesionales-de-fp-a-ramas-de-conocimiento-de-grados-pdf',
        'fpR': fpR,
        'checked': '2026-12-03',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada;', len(fpR), 'ziklo EHUtik aldentzen dira:', fpR)
    print('baztertuak:', bad)
    for d in degrees:
        print(f"  {d['key']:10} {d['campus']['cas']:18} {d['cas'][:55]:55} " + ' '.join(
            f"{y[2:]}:{'*' if v['f'] == '*' else v['c']}{v['f'] if v['f'] in ('S', 'P', 'E') else ''}" for y, v in d['h'].items()))


if __name__ == '__main__':
    main()
