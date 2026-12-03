#!/usr/bin/env python3
"""La Laguna (ULL): haztapenak → haztapenak.json {errenkadaren izena: {ikasgaia: koef}}.

Erabilera: python3 haztapenak.py   (pdftoppm eta swiftc behar dira; macOS)

Iturriak (ull.es → Admisión → PAU → Ponderaciones de las titulaciones de la ULL; irudi-PDFak, testurik gabe):
  pdf/ponderaciones_grados.pdf  "Ponderación de materias troncales según Grado · Admisión a Grados · Curso 2025-2026 y
                                 siguientes" (Consejo de Gobierno, 2023-05-31). 1. orria = taula (46 gradu); 2. orria = oharrak.
  pdf/ponderaciones_dobles.pdf  "Admisión a Dobles Grados · Curso 2026-2027 y siguientes" (8 gradu bikoitz).
PDFak 300 dpi-tan errendatzen dira eta `tresnak/gridcells.swift`-ek sareta eta gelaxka bakoitzaren balioa (hutsik / 0,1 /
0,2) pixeletatik irakurtzen ditu. Emaitza irudiarekin gelaxkaz gelaxka egiaztatu da (2026-12-03); gradu bikoitzen taulan
bi gelaxka gaizki sailkatzen ditu (`FIX`, eskuz egiaztatuak).
Zutabeak (32, bi tauletan ordena berean): Ciencias (7), Humanidades y CC. Sociales (6), Artes (10), Lengua extranjera (4),
Materias generales (5). Lau atzerriko hizkuntzek balio bera dute errenkada guztietan → `atzerri1`. ULLren oharra: fase
orokorreko eta hautazko faseko ikasgaiek haztatu dezakete (gutxienez 5), beraz fase orokorrekoak (gaztelania, historia,
filosofia, atzerriko hizkuntza) ere gordetzen dira.
"""
import json, os, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ['biologia', 'marrazketa_teknikoa', 'fisika', 'geologia', 'kimika', 'teknologia', 'matematika',
        'enpresa', 'geografia', 'latina', 'greziera', 'artearen_historia', 'mate_gz',
        'arte_eszenikoak', 'musika_analisia', 'korua', 'musika_historia', 'literatura_dramatikoa', 'diseinua',
        'marrazketa_artistikoa', 'teknika_grafikoak', 'marrazketa_teknikoa_ap', 'oinarri_artistikoak',
        'atzerri1', 'atzerri1', 'atzerri1', 'atzerri1',  # Inglés, Francés, Alemán, Italiano
        'zientzia_orokorrak', 'mugimenduak', 'gaztelania', 'espainiako_historia', 'filosofiaren_historia']
ROWS = ['Bellas Artes', 'Conservación y Restauración', 'Diseño', 'Español: Lengua y Literatura', 'Estudios Clásicos',
        'Estudios Francófonos', 'Estudios Ingleses', 'Filosofía', 'Historia', 'Historia del Arte',
        'Biología', 'Ciencias Ambientales', 'Física', 'Matemáticas', 'Química',
        'Enfermería', 'Farmacia', 'Fisioterapia', 'Logopedia', 'Medicina', 'Nutrición Humana y Dietética', 'Psicología',
        'ADE', 'Antropología Social y Cultural', 'CAFyD', 'Contabilidad y Finanzas', 'Derecho', 'Economía',
        'Geografía y Ordenación del Territorio', 'Maestro Educación Infantil', 'Maestro Educación Primaria', 'Pedagogía',
        'Periodismo', 'Relaciones Laborales', 'Sociología', 'Trabajo Social', 'Turismo',
        'Arquitectura Técnica', 'Ing. Electrónica Industrial y Automática', 'Ing. Agrícola y del Medio Rural', 'Ing. Civil',
        'Ing. Informática', 'Ing. Mecánica', 'Ing. Química Industrial', 'Náutica y Transporte Marítimo', 'Tecnologías Marinas']
DROWS = ['D Bellas Artes + Diseño', 'D Español + Estudios Clásicos', 'D Estudios Ingleses + Francófonos',
         'D Historia + Geografía', 'D Historia + Historia del Arte', 'D Derecho + Relaciones Laborales',
         'D Sociología + Antropología', 'D Náutica + Tecnologías Marinas']
# (pdf, eskualdea x0 x1 y0 y1 300 dpi-ko irudian, errenkadak)
TABLES = [('ponderaciones_grados.pdf', (800, 4620, 760, 3180), ROWS),
          ('ponderaciones_dobles.pdf', (900, 4720, 990, 2050), DROWS)]
FIX = {  # sailkatzailearen bi hutsak gradu bikoitzen taulan (irudian eskuz egiaztatuak)
    ('D Bellas Artes + Diseño', 8): '1',     # Geografía 0,1
    ('D Historia + Geografía', 23): '1',     # Inglés "0.1" (puntuarekin idatzia)
}


def main():
    tmp = tempfile.mkdtemp()
    tool = os.path.join(tmp, 'gridcells')
    subprocess.run(['swiftc', '-O', os.path.join(HERE, 'tresnak', 'gridcells.swift'), '-o', tool], check=True)
    res = {}
    for pdf, box, names in TABLES:
        png = os.path.join(tmp, pdf[:-4])
        subprocess.run(['pdftoppm', '-r', '300', '-png', '-f', '1', '-l', '1', '-singlefile',
                        os.path.join(HERE, 'pdf', pdf), png], check=True)
        out = subprocess.run([tool, png + '.png'] + [str(x) for x in box], capture_output=True, text=True,
                             check=True).stdout.splitlines()
        rows = [l.split()[1] for l in out[2:]]
        assert len(rows) == len(names) and all(len(r) == len(COLS) for r in rows), (pdf, len(rows))
        for name, cells in zip(names, rows):
            cells = [FIX.get((name, i), c) for i, c in enumerate(cells)]
            lang = set(cells[23:27])
            assert len(lang) == 1, (name, cells[23:27])  # lau hizkuntzak berdin
            res[name] = {COLS[i]: int(c) / 10 for i, c in enumerate(cells) if c != '.' and not 23 < i < 27}
    json.dump(res, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(res), 'errenkada,', sum(map(len, res.values())), 'koefiziente')


if __name__ == '__main__':
    main()
