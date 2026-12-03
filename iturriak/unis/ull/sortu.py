#!/usr/bin/env python3
"""La Laguna (ULL): pack.json sortzen du.

Erabilera: python3 haztapenak.py && python3 sortu.py

Sarrerak:
  haztapenak.json  errenkada bakoitzaren koefizienteak (46 gradu + 8 gradu bikoitz).
  `G` taula (behean): izena, campusa, adarra, haztapen-errenkada eta ebaki-notak, ULLren PDFetatik eskuz jasoak:
    pdf/notas-corte_2024-25.pdf, pdf/notas-corte_2025-26.pdf, pdf/notas-corte-dobles_2025-26.pdf (irudiak: macOS
    Vision OCR + irudiarekin egiaztatuak), pdf/notas-corte_2026-27.pdf, pdf/notas-corte-dobles_2026-27.pdf (testua).
Ebaki-nota = kupo orokorreko azken onartuaren onarpen-nota (Batxilergoa + PAU, GELH edo UNED), irailaren 30ean.
Markak (PDFetako legenda):
  (1) ohiko deialdian plazak hutsik geratu ziren; nota ezohiko deialdikoa da → "E"
      (gradu bikoitzetan: "quedaron plazas vacantes en dicho cupo una vez finalizada la convocatoria ordinaria" → "E")
  (2) ezohiko deialdiaren ondoren ere plazak hutsik (5,000) → "*"
2022 eta 2023: ULLren PDF zaharrak Google Drive-n daude baina saioa hasi behar da (2026-12-03) → urte horiek gabe.
Plazak: ULLk ez du gradu guztien eskaintza dokumentu bakar batean argitaratzen → null.
Gradu bikoitzak 2025-26an hasi ziren (Nautika + Itsas Teknologiak 2026-27an).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = ['2024', '2025', '2026']
LL = ('La Laguna', 'La Laguna')
SC = ('Santa Cruz de Tenerife', 'Santa Cruz de Tenerife')
LP = ('Santa Cruz de La Palma', 'Santa Cruz de La Palma')
AD = ('Adeje', 'Adeje')
# gakoa: (izena gaztelaniaz, campusa, adarra, haztapen-errenkada, [2024, 2025, 2026], oharra eus|cas)
# balioak: '9,054' · '9,528(1)' → E · '5(2)' → * · None = ez zegoen
G = {
    # Arte eta Humanitateak
    'bellas_artes': ('Bellas Artes', LL, 1, 'Bellas Artes', ['5,325', '7,233', '9,528(1)']),
    'conservacion': ('Conservación y Restauración de Bienes Culturales', LL, 1, 'Conservación y Restauración', ['5(2)', '5(2)', '5(2)']),
    'diseno': ('Diseño', LL, 1, 'Diseño', ['8,394', '9,938', '9,054']),
    'espanol': ('Español: Lengua y Literatura', LL, 1, 'Español: Lengua y Literatura', ['5(2)', '8,654(1)', '5(2)']),
    'clasicos': ('Estudios Clásicos', LL, 1, 'Estudios Clásicos', ['5(2)', '5(2)', '5(2)']),
    'francofonos': ('Estudios Francófonos Aplicados', LL, 1, 'Estudios Francófonos', ['5(2)', '5(2)', '5(2)']),
    'ingleses': ('Estudios Ingleses', LL, 1, 'Estudios Ingleses', ['6,683(1)', '5(2)', '5(2)']),
    'filosofia': ('Filosofía', LL, 1, 'Filosofía', ['5(2)', '8,064(1)', '5(2)']),
    'historia': ('Historia', LL, 1, 'Historia', ['5(2)', '5,912', '5(2)']),
    'historia_arte': ('Historia del Arte', LL, 1, 'Historia del Arte', ['7,180(1)', '5(2)', '5(2)']),
    # Zientziak
    'biologia': ('Biología', LL, 2, 'Biología', ['10,294', '9,748', '9,795']),
    'ambientales': ('Ciencias Ambientales', LL, 2, 'Ciencias Ambientales', ['8,006', '7,710', '5,508']),
    'fisica': ('Física', LL, 2, 'Física', ['10,418', '10,665', '9,059']),
    'matematicas': ('Matemáticas', LL, 2, 'Matemáticas', ['10,980', '9,691', '7,026']),
    'quimica': ('Química', LL, 2, 'Química', ['6,855', '7,538', '6,121']),
    # Osasun Zientziak
    'enfermeria': ('Enfermería', LL, 3, 'Enfermería', ['12,117', '11,840', '11,770']),
    'enfermeria_candelaria': ('Enfermería (E. U. Nuestra Señora de Candelaria)', SC, 3, 'Enfermería', ['12,146', '11,826', '11,788'],
                              'Zentro atxikia: Escuela Universitaria de Enfermería Nuestra Señora de Candelaria.|'
                              'Centro adscrito: Escuela Universitaria de Enfermería Nuestra Señora de Candelaria.'),
    'enfermeria_lapalma': ('Enfermería (La Palma)', LP, 3, 'Enfermería', ['11,686', '11,060', '10,760'],
                           'La Palma uhartean ematen da.|Se imparte en la isla de La Palma.'),
    'farmacia': ('Farmacia', LL, 3, 'Farmacia', ['10,216', '9,776', '9,540']),
    'fisioterapia': ('Fisioterapia', LL, 3, 'Fisioterapia', ['11,536', '11,402', '10,770']),
    'logopedia': ('Logopedia', LL, 3, 'Logopedia', ['7,122', '7,700', '6,639']),
    'medicina': ('Medicina', LL, 3, 'Medicina', ['12,833', '12,573', '12,318']),
    'nutricion': ('Nutrición Humana y Dietética', LL, 3, 'Nutrición Humana y Dietética', ['9,559', '9,203', '8,605']),
    'psicologia': ('Psicología', LL, 3, 'Psicología', ['9,555', '9,762', '9,210']),
    # Gizarte eta Lege Zientziak
    'ade': ('Administración y Dirección de Empresas', LL, 4, 'ADE', ['8,140(1)', '8,450', '5,527']),
    'antropologia': ('Antropología Social y Cultural', LL, 4, 'Antropología Social y Cultural', ['5(2)', '5(2)', '5(2)']),
    'cafyd': ('Ciencias de la Actividad Física y del Deporte', LL, 4, 'CAFyD', ['10,327', '11,023', '10,794']),
    'contabilidad': ('Contabilidad y Finanzas', LL, 4, 'Contabilidad y Finanzas', ['5(2)', '5(2)', '5(2)']),
    'derecho': ('Derecho', LL, 4, 'Derecho', ['6,766', '8,975', '7,813']),
    'economia': ('Economía', LL, 4, 'Economía', ['5(2)', '5(2)', '5(2)']),
    'geografia': ('Geografía y Ordenación del Territorio', LL, 4, 'Geografía y Ordenación del Territorio', ['5(2)', '5(2)', '5(2)']),
    'infantil': ('Maestro en Educación Infantil', LL, 4, 'Maestro Educación Infantil', ['9,290', '9,430', '9,335']),
    'primaria': ('Maestro en Educación Primaria', LL, 4, 'Maestro Educación Primaria', ['10,061', '9,976', '9,825']),
    'pedagogia': ('Pedagogía', LL, 4, 'Pedagogía', ['5(2)', '5,891', '7,460']),
    'periodismo': ('Periodismo', LL, 4, 'Periodismo', ['8,170', '7,528', '7,538']),
    'rrll': ('Relaciones Laborales', LL, 4, 'Relaciones Laborales', ['5(2)', '7,468(1)', '5(2)']),
    'sociologia': ('Sociología', LL, 4, 'Sociología', ['5(2)', '5(2)', '5(2)']),
    'trabajo_social': ('Trabajo Social', LL, 4, 'Trabajo Social', ['7,250', '7,530', '7,480']),
    'turismo': ('Turismo', LL, 4, 'Turismo', ['5(2)', '5(2)', '5(2)']),
    'turismo_adeje': ('Turismo (Adeje)', AD, 4, 'Turismo', ['5(2)', '5(2)', '5(2)'],
                      'Adejeko taldea (Tenerife hegoaldea).|Grupo de Adeje (sur de Tenerife).'),
    # Ingeniaritza eta Arkitektura
    'arq_tecnica': ('Arquitectura Técnica', LL, 5, 'Arquitectura Técnica', ['5(2)', '5(2)', '5(2)']),
    'electronica': ('Ingeniería Electrónica Industrial y Automática', LL, 5, 'Ing. Electrónica Industrial y Automática', ['7,750', '7,570', '7,770']),
    'agricola': ('Ingeniería Agrícola y del Medio Rural', LL, 5, 'Ing. Agrícola y del Medio Rural', ['5(2)', '5(2)', '5(2)']),
    'civil': ('Ingeniería Civil', LL, 5, 'Ing. Civil', ['8,675(1)', '7,333(1)', '6,670(1)']),
    'informatica': ('Ingeniería Informática', LL, 5, 'Ing. Informática', ['9,206', '8,171', '8,082']),
    'mecanica': ('Ingeniería Mecánica', LL, 5, 'Ing. Mecánica', ['9,116', '8,998', '7,593']),
    'quimica_ind': ('Ingeniería Química Industrial', LL, 5, 'Ing. Química Industrial', ['6,685(1)', '5,431', '5,871(1)']),
    'nautica': ('Náutica y Transporte Marítimo', SC, 5, 'Náutica y Transporte Marítimo', ['7,110(1)', '5(2)', '5(2)']),
    'tec_marinas': ('Tecnologías Marinas', SC, 5, 'Tecnologías Marinas', ['5(2)', '5(2)', '5(2)']),
    # Gradu bikoitzak
    'd_bbaa_diseno': ('Doble Grado en Bellas Artes (Mención Dibujo, Ilustración y Animación) y Diseño', LL, 1,
                      'D Bellas Artes + Diseño', [None, '11,450', '11,807']),
    'd_espanol_clasicos': ('Doble Grado en Español: Lengua y Literatura y Estudios Clásicos', LL, 1,
                           'D Español + Estudios Clásicos', [None, '7,104', '11,013']),
    'd_ingleses_francofonos': ('Doble Grado en Estudios Ingleses y Estudios Francófonos Aplicados', LL, 1,
                               'D Estudios Ingleses + Francófonos', [None, '5,576(1)', '6,231(1)']),
    'd_historia_geografia': ('Doble Grado en Historia y Geografía y Ordenación del Territorio', LL, [1, 4],
                             'D Historia + Geografía', [None, '6,312(1)', '7,828(1)']),
    'd_historia_arte': ('Doble Grado en Historia e Historia del Arte', LL, 1,
                        'D Historia + Historia del Arte', [None, '7,735(1)', '6,528(1)']),
    'd_derecho_rrll': ('Doble Grado en Derecho y Relaciones Laborales', LL, 4,
                       'D Derecho + Relaciones Laborales', [None, '11,113', '8,078']),
    'd_sociologia_antropologia': ('Doble Grado en Sociología y Antropología Social y Cultural', LL, 4,
                                  'D Sociología + Antropología', [None, '5,787(1)', '5,896(1)']),
    'd_nautica_marinas': ('Doble Grado en Náutica y Transporte Marítimo y en Tecnologías Marinas', SC, 5,
                          'D Náutica + Tecnologías Marinas', [None, None, '5,335(1)']),
}


def val(s):
    if s.endswith('(2)'):
        return None, '*'
    f = 'E' if s.endswith('(1)') else ''
    return float(s.removesuffix('(1)').replace(',', '.')), f


def main():
    W = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    weights, degrees, rows = {}, [], {}
    for k, (cas, camp, rama, wk, cuts, *note) in G.items():
        rk = rows.setdefault(wk, 'R%d' % (len(rows) + 1))
        weights[rk] = W[wk]
        h = {}
        for y, s in zip(YEARS, cuts):
            if s:
                c, f = val(s)
                h[y] = {'p': None, 'c': c, 'f': f}
        d = {'key': k, 'campus': {'eus': camp[0], 'cas': camp[1]}, 'eus': cas, 'cas': cas,
             'w': [rk], 'rama': rama if isinstance(rama, list) else [rama], 'h': h}
        if note:
            e, c_ = note[0].split('|')
            d['note'] = {'eus': e, 'cas': c_}
        degrees.append(d)
        print(f"{k:26} {cas[:44]:44} {camp[0][:10]:10} " + ' '.join(f"{y}:{v['c'] or '-'}{v['f']}" for y, v in h.items()))
    assert set(rows) == set(W), set(W) - set(rows)
    pack = {
        'uni': {
            'code': 'ull',
            'short': {'eus': 'Kanariak (ULL)', 'cas': 'Canarias (ULL)'},
            'pub': {'eus': 'ULLk', 'cas': 'la ULL'},
            'name': {'eus': 'La Lagunako Unibertsitatea (ULL)', 'cas': 'Universidad de La Laguna (ULL)'},
            'comm': {'eus': 'Kanariak', 'cas': 'Canarias'},
            'max': 5,
            'src': {'cuts': 'https://www.ull.es/admision-becas/pau/notas-de-corte/',
                    'weights': 'https://www.ull.es/admision-becas/pau/ponderaciones-las-titulaciones-la-ull/',
                    'prein': 'https://www.ull.es/admision-becas/admision-a-titulaciones-oficiales-de-grado/preinscripcion/'},
            'fpPrio': False,
            'fpSrc': 'https://www.ull.es/admision-becas/admision-a-titulaciones-oficiales-de-grado/preinscripcion/',
            'checked': '2026-12-03',
        },
        'weights': weights,
        'degrees': degrees,
    }
    json.dump(pack, open(os.path.join(HERE, 'pack.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')


if __name__ == '__main__':
    main()
