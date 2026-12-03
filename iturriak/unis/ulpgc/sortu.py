#!/usr/bin/env python3
"""Las Palmas de Gran Canaria (ULPGC): pack.json sortzen du.

Erabilera: python3 sortu.py

www.ulpgc.es-k 403 itzultzen dio curl-i: PDFak nabigatzailean irakurri dira, haien testu-geruzatik
(`tresnak/pdf_testua.js`, 2026-12-03), eta balioak hemen daude, eskuz egiaztatuak.

Iturriak (www.ulpgc.es/acceso/ofertplazas eta /gestion-academica/materiasdeponderacion):
  NC  notas_de_corte_definitivas_2022-2023_final_de_procedimiento.pdf, …_2023-2024_20_diciembre.pdf,
      …_2024-2025.pdf, …_2025-2026.pdf, notas_de_notas_de_corte_definitivas_2026-2027.pdf
      (gestion-academica/): kupo orokorreko ("General") azken onartuaren onarpen-nota, epe goiztiar edo arruntean
      aurre-matrikulatu eta ohiko deialdian baldintzak betetzen zituztenen artean, prozedura osoaren amaieran.
      5 = eskatzaile horiek guztiak sartu ziren → "*" (PDFan marroiz: haien ondoren itxaron-zerrenda geratu zen
      berandu etorritakoentzat; ez du aldaketarik ekartzen hemen).
  PL  limites_admision_curso_academico_2026-27.pdf: plazak 2026-27.
  W   ponderaciones_2027_tabla_unica.pdf ("Materias ponderables por grados universitarios (PAU 2027)", admisioa
      2027-28; 46 gradu × 32 ikasgai). Gradu bikoitzak: "se aplicarán las ponderaciones más favorables de cualquiera
      de los dos grados" → bi errenkadak (`w`), simulagailuak onena hartzen du.
Egiaztapenak: 2025-26ko balioak = ULPGCren ikasleentzako gida (GuiaEstudiantesAcceso20267_1.pdf, 12. or., plazak eta
notak). Lerro nahasiak (2022 Seguridad, 2023 Primaria "9,7", 2024 Civil) koordenatuekin begiratu dira: 2022ko
Seguridad y Control de Riesgos-ek ez du balio orokorrik → urte hori gabe.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = ['2022', '2023', '2024', '2025', '2026']
SUBJ = ['biologia', 'marrazketa_teknikoa', 'fisika', 'geologia', 'kimika', 'teknologia', 'matematika',
        'enpresa', 'geografia', 'greziera', 'latina', 'filosofiaren_historia', 'artearen_historia', 'mate_gz',
        'arte_eszenikoak', 'musika_analisia', 'korua', 'musika_historia', 'literatura_dramatikoa', 'diseinua',
        'marrazketa_artistikoa', 'teknika_grafikoak', 'marrazketa_teknikoa_ap', 'oinarri_artistikoak',
        'atzerri1', 'atzerri1', 'atzerri1', 'atzerri1',  # Inglés, Francés, Alemán, Italiano (beti berdinak)
        'zientzia_orokorrak', 'mugimenduak', 'gaztelania', 'espainiako_historia']
# PDFko zutabeak (graduak) → 32 karaktere, SUBJ ordenan: "." ez du haztatzen, "1" = 0,1, "2" = 0,2
W = {
    'FILOLOGÍA HISPÁNICA': '........22222.2...21...21111.121',
    'LENGUAS MODERNAS': '........12222.1...1....22222.121',
    'HISTORIA': '.......12222211........21111.112',
    'TRADUCCIÓN E INTERPRETACIÓN INGLÉS - ALEMÁN': '.......22222221...1....22222.12.',
    'TRADUCCIÓN E INTERPRETACIÓN INGLÉS - FRANCÉS': '.......22222221...1....22222.12.',
    'CIENCIAS DEL MAR': '2.222.2......1..................',
    'BIOTECNOLOGÍA': '2.22222......2..................',
    'ENFERMERÍA (GRAN CANARIA)': '2.1.2.1......1..................',
    'ENFERMERÍA (LANZAROTE)': '2.1.2.1......1..................',
    'ENFERMERÍA (FUERTEVENTURA)': '2.1.2.1......1..................',
    'FISIOTERAPIA': '2.1.2.1......1..................',
    'MEDICINA': '2.1.2.1......1..................',
    'PSICOLOGÍA (NO PRESENCIAL)': '2.1.2.2....1.2..................',
    'VETERINARIA': '2.1.2.1......1..................',
    'EDUCACIÓN SOCIAL': '22222222222222222222222222222222',
    'EDUCACIÓN INFANTIL': '22222222222222222222222222222222',
    'EDUCACIÓN PRIMARIA': '22222222222222222222222222222222',
    'EDUCACIÓN PRIMARIA NO PRESENCIAL': '22222222222222222222222222222222',
    'DERECHO': '1...1.12212212..........1111..21',
    'RELACIONES LABORALES Y RR. HH.': '......12211212..........1111..21',
    'RELACIONES LABORALES Y RR. HH. (NO PRESENCIAL)': '......12211212..........1111..21',
    'TRABAJO SOCIAL': '......12111212..........1111.1..',
    'TRABAJO SOCIAL (NO PRESENCIAL)': '......12111212..........1111.1..',
    'ECONOMÍA': '1.1.1.22211112..........1111....',
    'ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS': '1.1.1.22211112..........1111....',
    'TURISMO (GRAN CANARIA)': '11111.122111121....1...22222.1..',
    'TURISMO (TAHICHE)': '11111.122111121....1...22222.1..',
    'GEOGRAFÍA, CC. TERRITORIALES Y MEDIO AMBIENTE': '11.2..122111121....1...11111.111',
    'CIENCIAS DE LA ACTIVIDAD FÍSICA Y EL DEPORTE': '2.1.1.2211111211.1......11112...',
    'SEGURIDAD Y CONTROL DE RIESGOS (NO PRESENCIAL)': '1.121.22212212..................',
    'ARQUITECTURA': '.22222211....1.....1............',
    'INGENIERÍA INFORMÁTICA': '.12.1221.....1.....1............',
    'INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL': '.22122221....1.....1............',
    'INGENIERÍA DE TECNOLOGÍAS DE TELECOMUNICACIÓN': '.12.122......1..................',
    'INGENIERÍA QUÍMICA': '.2212221.....1.....1............',
    'INGENIERÍA EN TECNOLOGÍA NAVAL': '.22122211....1.....1............',
    'INGENIERÍA GEOMÁTICA': '.22222211....1.....1............',
    'INGENIERÍA CIVIL': '.22222211....1.....1............',
    'DISEÑO INDUSTRIAL Y DESARROLLO DE PRODUCTOS': '.22.2221.....1.....1............',
    'INGENIERÍA QUÍMICA INDUSTRIAL': '12212221.....1.....1............',
    'INGENIERÍA ELÉCTRICA': '.22.2221.....1.....1............',
    'INGENIERÍA ELECTRÓNICA INDUSTRIAL Y AUTOMÁTICA': '.22.2221.....1.....1............',
    'INGENIERÍA MECÁNICA': '.22.2221.....1.....1............',
    'CIENCIA E INGENIERÍA DE DATOS': '.12.1221.....1.....1............',
    'INGENIERÍA BIOMÉDICA': '212.2221.....1.....1............',
    'INGENIERÍA FÍSICA Y MATEMÁTICA': '..2..12......1..................',
}
GC = ('Gran Canaria', 'Gran Canaria')
LZ = ('Lanzarote', 'Lanzarote')
FV = ('Fuerteventura', 'Fuerteventura')
ON = ('Online', 'En línea')
NP = 'Online (ez presentziala).|No presencial.'
# gakoa: (izena gaztelaniaz, campusa, haztapen-errenkadak, plazak 2026-27, notak [2022…2026] (None = ez zegoen), oharra eus|cas, baldintza eus|cas)
G = {
    'historia': ('Historia', GC, ['HISTORIA'], 100, ['5', '5', '5', '5', '5']),
    'geografia': ('Geografía, Ciencias Territoriales y Medio Ambiente', GC, ['GEOGRAFÍA, CC. TERRITORIALES Y MEDIO AMBIENTE'], 50,
                  ['5', '5', '5', '5', '5'], '2025 arte: Geografía y Ordenación del Territorio.|Hasta 2025: Geografía y Ordenación del Territorio.'),
    'filologia_hispanica': ('Filología Hispánica', GC, ['FILOLOGÍA HISPÁNICA'], 80, ['5', '5', '5', '5', '5'],
                            '2025 arte: Lengua Española y Literaturas Hispánicas.|Hasta 2025: Lengua Española y Literaturas Hispánicas.'),
    'lenguas_modernas': ('Lenguas Modernas', GC, ['LENGUAS MODERNAS'], 100, ['5', '5', '5', '5', '5']),
    'ti_aleman': ('Traducción e Interpretación: Inglés-Alemán', GC, ['TRADUCCIÓN E INTERPRETACIÓN INGLÉS - ALEMÁN'], 40, ['9,868', '5', '8,500', '5', '5']),
    'ti_frances': ('Traducción e Interpretación: Inglés-Francés', GC, ['TRADUCCIÓN E INTERPRETACIÓN INGLÉS - FRANCÉS'], 50, ['10,222', '5', '5', '5', '5']),
    'ciencias_mar': ('Ciencias del Mar', GC, ['CIENCIAS DEL MAR'], 100, ['5', '5', '5', '5', '6,052']),
    'biotecnologia': ('Biotecnología', GC, ['BIOTECNOLOGÍA'], 50, [None, None, None, '10,873', '10,880']),
    'enfermeria': ('Enfermería', GC, ['ENFERMERÍA (GRAN CANARIA)'], 150, ['11,879', '11,875', '11,980', '11,810', '11,390']),
    'enfermeria_lanzarote': ('Enfermería (Lanzarote)', LZ, ['ENFERMERÍA (LANZAROTE)'], 50, ['11,290', '11,215', '11,001', '10,846', '10,630']),
    'enfermeria_fuerteventura': ('Enfermería (Fuerteventura)', FV, ['ENFERMERÍA (FUERTEVENTURA)'], 50, ['11,306', '11,170', '11,063', '10,986', '10,530']),
    'fisioterapia': ('Fisioterapia', GC, ['FISIOTERAPIA'], 75, ['11,169', '11,154', '10,993', '10,942', '10,921']),
    'medicina': ('Medicina', GC, ['MEDICINA'], 150, ['12,924', '12,741', '12,576', '12,594', '12,495']),
    'psicologia': ('Psicología (no presencial)', ON, ['PSICOLOGÍA (NO PRESENCIAL)'], 80, [None, None, None, None, '8,491'], NP),
    'veterinaria': ('Veterinaria', GC, ['VETERINARIA'], 72, ['11,209', '11,382', '11,340', '11,174', '11,040']),
    'educacion_social': ('Educación Social', GC, ['EDUCACIÓN SOCIAL'], 65, ['7,860', '8,070', '6,290', '5', '5']),
    'infantil': ('Educación Infantil', GC, ['EDUCACIÓN INFANTIL'], 100, ['9,916', '9,356', '10,173', '9,826', '9,504']),
    'primaria': ('Educación Primaria', GC, ['EDUCACIÓN PRIMARIA'], 190, ['9,887', '9,7', '10,231', '10,111', '9,914']),
    'primaria_np': ('Educación Primaria (no presencial)', ON, ['EDUCACIÓN PRIMARIA NO PRESENCIAL'], 240, ['5,919', '6,801', '6,580', '6,770', '7,156'], NP),
    'derecho': ('Derecho', GC, ['DERECHO'], 450, ['5', '5', '5', '5', '5']),
    'rrll': ('Relaciones Laborales y Recursos Humanos', GC, ['RELACIONES LABORALES Y RR. HH.'], 125, ['5', '5', '5', '5', '5']),
    'rrll_np': ('Relaciones Laborales y Recursos Humanos (no presencial)', ON, ['RELACIONES LABORALES Y RR. HH. (NO PRESENCIAL)'], 125, ['5', '5', '5', '5', '5'], NP),
    'trabajo_social': ('Trabajo Social', GC, ['TRABAJO SOCIAL'], 110, ['7,360', '5', '6,414', '5', '5']),
    'trabajo_social_np': ('Trabajo Social (no presencial)', ON, ['TRABAJO SOCIAL (NO PRESENCIAL)'], 110, ['5', '5', '5', '5', '5'], NP),
    'economia': ('Economía', GC, ['ECONOMÍA'], 90, ['5', '5', '5', '5', '5']),
    'ade': ('Administración y Dirección de Empresas', GC, ['ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS'], 280, ['5', '5', '5', '5', '5']),
    'turismo': ('Turismo', GC, ['TURISMO (GRAN CANARIA)'], 105, ['5', '5', '5', '5', '5']),
    'turismo_lanzarote': ('Turismo (Lanzarote)', LZ, ['TURISMO (TAHICHE)'], 50, ['5', '5', '5', '5', '5'],
                          'Lanzaroteko Turismo Eskola (Tahiche), zentro atxikia.|Escuela de Turismo de Lanzarote (Tahíche), centro adscrito.'),
    'cafyd': ('Ciencias de la Actividad Física y del Deporte', GC, ['CIENCIAS DE LA ACTIVIDAD FÍSICA Y EL DEPORTE'], 100,
              ['8,236', '7,930', '9,516', '9,872', '9,878'], None,
              'Sarbide-proba espezifikoa gainditu behar da.|Hay que superar la prueba específica de acceso.'),
    'seguridad_np': ('Seguridad y Control de Riesgos (no presencial)', ON, ['SEGURIDAD Y CONTROL DE RIESGOS (NO PRESENCIAL)'], 100, [None, '5', '5', '5', '5'], NP),
    'arquitectura': ('Arquitectura', GC, ['ARQUITECTURA'], 150, ['5', '5', '5', '5', '5']),
    'informatica': ('Ingeniería Informática', GC, ['INGENIERÍA INFORMÁTICA'], 200, ['6,302', '5', '5', '5', '5']),
    'organizacion': ('Ingeniería en Organización Industrial', GC, ['INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL'], 50, ['5', '5', '5', '5', '5']),
    'telecomunicacion': ('Ingeniería de Tecnologías de Telecomunicación', GC, ['INGENIERÍA DE TECNOLOGÍAS DE TELECOMUNICACIÓN'], 75, ['5', '5', '5', '5', '5']),
    'quimica': ('Ingeniería Química', GC, ['INGENIERÍA QUÍMICA'], 90, ['5', '5', '5', '5', '5']),
    'naval': ('Ingeniería en Tecnología Naval', GC, ['INGENIERÍA EN TECNOLOGÍA NAVAL'], 50, ['5', '5', '5', '5', '5']),
    'geomatica': ('Ingeniería Geomática', GC, ['INGENIERÍA GEOMÁTICA'], 50, ['5', None, None, '5', '5']),
    'civil': ('Ingeniería Civil', GC, ['INGENIERÍA CIVIL'], 125, ['5', '5', '5', '5', '5']),
    'diseno_industrial': ('Ingeniería en Diseño Industrial y Desarrollo de Productos', GC, ['DISEÑO INDUSTRIAL Y DESARROLLO DE PRODUCTOS'], 100, ['5', '5', '5', '5', '5']),
    'quimica_industrial': ('Ingeniería Química Industrial', GC, ['INGENIERÍA QUÍMICA INDUSTRIAL'], 50, ['5', '5', '5', '5', '5']),
    'electrica': ('Ingeniería Eléctrica', GC, ['INGENIERÍA ELÉCTRICA'], 50, ['5', '5', '5', '5', '5']),
    'electronica': ('Ingeniería Electrónica Industrial y Automática', GC, ['INGENIERÍA ELECTRÓNICA INDUSTRIAL Y AUTOMÁTICA'], 50, ['5', '5', '5', '5', '5']),
    'mecanica': ('Ingeniería Mecánica', GC, ['INGENIERÍA MECÁNICA'], 80, ['5', '5', '6,344', '5', '7,930']),
    'datos': ('Ciencia e Ingeniería de Datos', GC, ['CIENCIA E INGENIERÍA DE DATOS'], 75, ['6,737', '5', '5', '5', '5']),
    'biomedica': ('Ingeniería Biomédica', GC, ['INGENIERÍA BIOMÉDICA'], 50, [None, '11,002', '9,776', '10,666', '9,930']),
    'fisica_matematica': ('Ingeniería Física y Matemática', GC, ['INGENIERÍA FÍSICA Y MATEMÁTICA'], 50, [None, '8,963', '9,096', '7,775', '9,843']),
    # gradu bikoitzak
    'd_ade_derecho': ('Doble Grado en Administración y Dirección de Empresas y Derecho', GC,
                      ['ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS', 'DERECHO'], 50, ['11,331', '5', '5', '5', '5']),
    'd_ade_turismo': ('Doble Grado en Administración y Dirección de Empresas y Turismo', GC,
                      ['ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS', 'TURISMO (GRAN CANARIA)'], 30, ['12,188', '5', '5', '5', '5']),
    'd_infantil_primaria': ('Doble Grado en Educación Infantil y Educación Primaria', GC,
                            ['EDUCACIÓN INFANTIL', 'EDUCACIÓN PRIMARIA'], 30, [None, None, '12,504', '11,524', '10,603']),
    'd_organizacion_ade': ('Doble Grado en Ingeniería en Organización Industrial y Administración y Dirección de Empresas', GC,
                           ['INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL', 'ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS'], 20, ['5', '5', '5', '5', '5']),
    'd_ti_aleman_frances': ('Doble Grado en Traducción e Interpretación Inglés-Alemán e Inglés-Francés', GC,
                            ['TRADUCCIÓN E INTERPRETACIÓN INGLÉS - ALEMÁN', 'TRADUCCIÓN E INTERPRETACIÓN INGLÉS - FRANCÉS'], 10,
                            ['13,308', '12,949', '13,248', '11,606', '7,340']),
    'd_ti_turismo': ('Doble Grado en Traducción e Interpretación Inglés-Alemán y Turismo', GC,
                     ['TRADUCCIÓN E INTERPRETACIÓN INGLÉS - ALEMÁN', 'TURISMO (GRAN CANARIA)'], 10, ['5', '5', '5', '5', '5']),
}


def main():
    weights, rows, degrees = {}, {}, []
    for name, s in W.items():
        assert len(s) == len(SUBJ) and len(set(s[24:28])) == 1, name  # lau atzerriko hizkuntzak berdin
        rows[name] = 'R%d' % (len(rows) + 1)
        weights[rows[name]] = {SUBJ[i]: int(c) / 10 for i, c in enumerate(s) if c != '.' and not 24 < i < 28}
    used = set()
    for k, (cas, camp, ws, places, cuts, *extra) in G.items():
        note, req = (extra + [None, None])[:2]
        used.update(ws)
        h = {}
        for y, v in zip(YEARS, cuts):
            if v is None:
                continue
            c = float(v.replace(',', '.'))
            h[y] = {'p': places if y == YEARS[-1] else None, 'c': None if c == 5 else c, 'f': '*' if c == 5 else ''}
        d = {'key': k, 'campus': {'eus': camp[0], 'cas': camp[1]}, 'eus': cas, 'cas': cas,
             'w': [rows[w] for w in ws], 'h': h}
        if note:
            e, c_ = note.split('|')
            d['note'] = {'eus': e, 'cas': c_}
        if req:
            e, c_ = req.split('|')
            d['req'] = {'eus': e, 'cas': c_}
        degrees.append(d)
        print(f"{k:22} {cas[:44]:44} {camp[0][:10]:10} " + ' '.join(f"{y}:{v['c'] or '-'}{v['f']}" for y, v in h.items()))
    assert used == set(W), set(W) - used
    pack = {
        'uni': {
            'code': 'ulpgc',
            'short': {'eus': 'Kanariak (ULPGC)', 'cas': 'Canarias (ULPGC)'},
            'pub': {'eus': 'ULPGCk', 'cas': 'la ULPGC'},
            'name': {'eus': 'Las Palmas de Gran Canariako Unibertsitatea (ULPGC)',
                     'cas': 'Universidad de Las Palmas de Gran Canaria (ULPGC)'},
            'comm': {'eus': 'Kanariak', 'cas': 'Canarias'},
            'max': 6,
            'src': {'cuts': 'https://www.ulpgc.es/acceso/ofertplazas',
                    'weights': 'https://www.ulpgc.es/gestion-academica/materiasdeponderacion',
                    'prein': 'https://www.ulpgc.es/acceso/preinscripcion'},
            'fpPrio': False,
            'fpSrc': 'https://www.ulpgc.es/sites/default/files/ArchivosULPGC/gestion-academica/instrucc_preinscripcion_y_matricula_2025_2026_0.pdf',
            'checked': '2026-12-03',
        },
        'weights': weights,
        'degrees': degrees,
    }
    json.dump(pack, open(os.path.join(HERE, 'pack.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')


if __name__ == '__main__':
    main()
