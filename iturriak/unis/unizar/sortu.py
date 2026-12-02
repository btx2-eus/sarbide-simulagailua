"""Zaragozako Unibertsitateko (UZ) paketea (pack.json) sortzen du irakurri.py eta haztapenak.py-ren JSONetatik.
Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py

- Ebaki-notak: kupo orokorra, "Definitivas" (prozesuaren amaiera, urria/azaroa), EHUren irizpide bera.
  "Ex" (ezohiko fasean bete zen azken plaza) → f: "E" (ohiko fasean eskatzaile guztiak sartu ziren).
- Graduak: 2026-27ko ebaki-notetakoak; kanpo, Turismoko Eskola Unibertsitarioa (zentro atxiki pribatua).
- Plazak: "Acuerdo de 4 de marzo de 2026 … oferta de plazas … 2026-2027" (PLACES, eskuz kopiatuta).
"""
import json, re, os, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = [2022, 2023, 2024, 2025, 2026]
EXCLUDE = {'ZARAGOZA|TURISMO'}  # E.U. de Turismo: zentro atxiki pribatua
CAMPUS = {'ZARAGOZA': ('Z', 'Zaragoza'), 'HUESCA': ('H', 'Huesca'), 'TERUEL': ('T', 'Teruel'),
          'LA ALMUNIA': ('LA', 'La Almunia de Doña Godina')}

# ebaki-notetako izena → haztapen-taulako izena (automatikoki bat ez datozenak)
WNAME = {
    'INTERNATIONAL BUSINESS': 'Empresa Internacional / International Business',
    'PROG. CONJ. DERECHO Y ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS': 'Programa conjunto Derecho y ADE (DADE)',
    'PROG. CONJ. FILOLOGÍA HISPÁNICA Y ESTUDIOS CLÁSICOS': 'Programa conjunto de Filología Hispánica y Estudios Clásicos',
    'PROG. CONJ. FÍSICA Y MATEMÁTICAS': 'Programa conjunto Física y Matemáticas - FisMat',
    'PROG. CONJ. MATEMÁTICAS E INGENIERÍA INFORMÁTICA': 'Programa conjunto Matemáticas e Ingeniería Informática',
    'PROG. CONJ. ING. MECATRÓNICA E ING. ORGANIZACIÓN INDUSTRIAL':
        'Programa conjunto Ingeniería Mecatrónica e Ingeniería de Organización Industrial',
    'PROG. CONJ. NUTRICIÓN HUM. Y DIETÉTICA Y CC. ACTIVIDAD FÍSICA Y DEPORTE':
        'Programa conjunto Nutrición Humana y Dietética y Ciencias de la Actividad Física y del Deporte',
    'PROG. CONJ. INGENIERÍA INFORMÁTICA Y ADMINISTRACIÓN Y DIRECCIÓN DE':
        'Programa conjunto Ingeniería Informática y Administración y Dirección de Empresas',
}
# izen zaharrak (campus|izena) → 2026ko izena
OLD = {
    'ZARAGOZA|GEOGRAFÍA Y ORDENACIÓN DEL TERRITORIO': 'GEOGRAFÍA, TERRITORIO y MEDIO AMBIENTE',
    'ZARAGOZA|INFORMACIÓN Y DOCUMENTACIÓN': 'GESTIÓN DE INFORMACIÓN Y CONTENIDOS DIGITALES',
    'ZARAGOZA|INGENIERÍA DE TECNOLOGÍAS Y SERVICIOS DE TELECOMUNICACIÓN': 'INGENIERÍA DE TECNOLOGÍAS DE TELECOMUNICACIÓN',
    'HUESCA|GESTIÓN Y ADMINISTRACIÓN PÚBLICA': 'GESTIÓN Y ADMINISTRACIÓN PÚBLICA (MODALIDAD PRESENCIAL)',
    'LA ALMUNIA|INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL': 'INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL (MODALIDAD PRESENCIAL)',
    'TERUEL|INGENIERÍA ELECTRÓNICA Y AUTOMÁTICA': 'INGENIERÍA ELECTRÓNICA Y AUTOMÁTICA (MODALIDAD PRESENCIAL)',
    'TERUEL|PROG. CONJ. INGENIERÍA INFORMÁTICA Y ADE': 'PROG. CONJ. INGENIERÍA INFORMÁTICA Y ADMINISTRACIÓN Y DIRECCIÓN DE',
}
# 2026-27ko plazak (UZ Gobernu Kontseilua, 2026-03-04; plazasadmision_2627.pdf)
PLACES = {
    'ZARAGOZA': {'ESTUDIOS EN ARQUITECTURA': 75, 'INGENIERÍA BIOMÉDICA': 60, 'INGENIERÍA DE TECNOLOGÍAS INDUSTRIALES': 180,
                 'INGENIERÍA ELÉCTRICA': 81, 'INGENIERÍA ELECTRÓNICA Y AUTOMÁTICA': 108,
                 'INGENIERIA EN DISEÑO INDUSTRIAL Y DESARROLLO DE PRODUCTO': 82,
                 'INGENIERÍA DE TECNOLOGÍAS DE TELECOMUNICACIÓN': 90, 'INGENIERÍA INFORMÁTICA': 190,
                 'INGENIERÍA MECÁNICA': 216, 'INGENIERÍA QUÍMICA': 85, 'PROG. CONJ. MATEMÁTICAS E INGENIERÍA INFORMÁTICA': 10,
                 'ENFERMERÍA': 176, 'FISIOTERAPIA': 60, 'TERAPIA OCUPACIONAL': 80, 'BIOTECNOLOGÍA': 66, 'FÍSICA': 100,
                 'GEOLOGÍA': 50, 'MATEMÁTICAS': 110, 'ÓPTICA Y OPTOMETRÍA': 60, 'PROG. CONJ. FÍSICA Y MATEMÁTICAS': 10,
                 'QUÍMICA': 150, 'ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS': 325, 'ECONOMÍA': 200,
                 'FINANZAS Y CONTABILIDAD': 150, 'INTERNATIONAL BUSINESS': 75, 'MARKETING E INVESTIGACIÓN DE MERCADOS': 150,
                 'RELACIONES LABORALES Y RECURSOS HUMANOS': 180, 'TRABAJO SOCIAL': 180, 'DERECHO': 308,
                 'PROG. CONJ. DERECHO Y ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS': 80, 'MAGISTERIO EN EDUCACIÓN INFANTIL': 120,
                 'MAGISTERIO EN EDUCACIÓN PRIMARIA': 240, 'ESTUDIOS CLÁSICOS': 25, 'ESTUDIOS INGLESES': 100,
                 'FILOLOGÍA HISPÁNICA': 65, 'FILOSOFÍA': 60, 'GEOGRAFÍA, TERRITORIO y MEDIO AMBIENTE': 30,
                 'GESTIÓN DE INFORMACIÓN Y CONTENIDOS DIGITALES': 30, 'HISTORIA': 150, 'HISTORIA DEL ARTE': 108,
                 'LENGUAS MODERNAS': 55, 'PERIODISMO': 60, 'PROG. CONJ. FILOLOGÍA HISPÁNICA Y ESTUDIOS CLÁSICOS': 5,
                 'MEDICINA': 220, 'CIENCIA Y TECNOLOGÍA DE LOS ALIMENTOS': 60, 'VETERINARIA': 146},
    'LA ALMUNIA': {'ARQUITECTURA TÉCNICA': 45, 'INGENIERÍA CIVIL': 54, 'INGENIERIA DE DATOS EN PROCESOS INDUSTRIALES': 60,
                   'INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL (MODALIDAD PRESENCIAL)': 40,
                   'INGENIERÍA DE ORGANIZACIÓN INDUSTRIAL (MODALIDAD VIRTUAL)': 20, 'INGENIERÍA MECATRÓNICA': 60,
                   'PROG. CONJ. ING. MECATRÓNICA E ING. ORGANIZACIÓN INDUSTRIAL': 10},
    'HUESCA': {'CIENCIAS AMBIENTALES': 54, 'INGENIERÍA AGROALIMENTARIA Y DEL MEDIO RURAL': 50, 'ENFERMERÍA': 59,
               'ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS': 65, 'GESTIÓN Y ADMINISTRACIÓN PÚBLICA (MODALIDAD PRESENCIAL)': 25,
               'GESTIÓN Y ADMINISTRACIÓN PÚBLICA (MODALIDAD VIRTUAL)': 40,
               'CIENCIAS DE LA ACTIVIDAD FÍSICA Y DEL DEPORTE': 62, 'MEDICINA': 45, 'NUTRICIÓN HUMANA Y DIETÉTICA': 56,
               'ODONTOLOGÍA': 36, 'PROG. CONJ. NUTRICIÓN HUM. Y DIETÉTICA Y CC. ACTIVIDAD FÍSICA Y DEPORTE': 10,
               'MAGISTERIO EN EDUCACIÓN INFANTIL': 120, 'MAGISTERIO EN EDUCACIÓN PRIMARIA': 120},
    'TERUEL': {'ENFERMERÍA': 36, 'INGENIERÍA ELECTRÓNICA Y AUTOMÁTICA (MODALIDAD PRESENCIAL)': 23,
               'INGENIERÍA ELECTRÓNICA Y AUTOMÁTICA (MODALIDAD VIRTUAL)': 10, 'INGENIERÍA INFORMÁTICA': 48,
               'PROG. CONJ. INGENIERÍA INFORMÁTICA Y ADMINISTRACIÓN Y DIRECCIÓN DE': 10,
               'ADMINISTRACIÓN Y DIRECCIÓN DE EMPRESAS': 45, 'BELLAS ARTES': 55, 'MAGISTERIO EN EDUCACIÓN INFANTIL': 120,
               'MAGISTERIO EN EDUCACIÓN PRIMARIA': 120, 'PSICOLOGÍA': 85, 'MEDICINA': 45},
}
CAS = {  # haztapen-taulako izena → izen erakutsia (gaztelaniaz)
    'Programa conjunto Derecho y ADE (DADE)': 'Programa conjunto Derecho y Administración y Dirección de Empresas (DADE)',
    'Programa conjunto Física y Matemáticas - FisMat': 'Programa conjunto Física y Matemáticas (FisMat)',
    'Programa conjunto de Filología Hispánica y Estudios Clásicos': 'Programa conjunto Filología Hispánica y Estudios Clásicos',
}
EUS = {
    'Administración y Dirección de Empresas': 'Enpresen Administrazioa eta Zuzendaritza',
    'Arquitectura Técnica': 'Arkitektura Teknikoa',
    'Bellas Artes': 'Arte Ederrak',
    'Biotecnología': 'Bioteknologia',
    'Ciencia y Tecnología de los Alimentos': 'Elikagaien Zientzia eta Teknologia',
    'Ciencias Ambientales': 'Ingurumen Zientziak',
    'Ciencias de la Actividad Física y del Deporte': 'Jarduera Fisikoaren eta Kirolaren Zientziak',
    'Derecho': 'Zuzenbidea',
    'Economía': 'Ekonomia',
    'Empresa Internacional / International Business': 'Nazioarteko Enpresa / International Business',
    'Enfermería': 'Erizaintza',
    'Estudios Clásicos': 'Ikasketa Klasikoak',
    'Estudios en Arquitectura': 'Arkitektura Ikasketak',
    'Estudios Ingleses': 'Ingeles Ikasketak',
    'Filología Hispánica': 'Filologia Hispanikoa',
    'Filosofía': 'Filosofia',
    'Finanzas y Contabilidad': 'Finantzak eta Kontabilitatea',
    'Física': 'Fisika',
    'Fisioterapia': 'Fisioterapia',
    'Geografía, Territorio y Medio Ambiente': 'Geografia, Lurraldea eta Ingurumena',
    'Geología': 'Geologia',
    'Gestión de Información y Contenidos Digitales': 'Informazioaren eta Eduki Digitalen Kudeaketa',
    'Gestión y Administración Pública': 'Kudeaketa eta Administrazio Publikoa',
    'Historia': 'Historia',
    'Historia del Arte': 'Artearen Historia',
    'Ingeniería Agroalimentaria y del Medio Rural': 'Nekazaritzako Elikagaien eta Landa Inguruneko Ingeniaritza',
    'Ingeniería Biomédica': 'Ingeniaritza Biomedikoa',
    'Ingeniería Civil': 'Ingeniaritza Zibila',
    'Ingeniería de Datos en Procesos Industriales': 'Datuen Ingeniaritza Prozesu Industrialetan',
    'Ingeniería de Organización Industrial': 'Antolakuntza Industrialeko Ingeniaritza',
    'Ingeniería de Tecnologías Industriales': 'Teknologia Industrialen Ingeniaritza',
    'Ingeniería de Tecnologías de Telecomunicación': 'Telekomunikazio Teknologien Ingeniaritza',
    'Ingeniería Eléctrica': 'Ingeniaritza Elektrikoa',
    'Ingeniería Electrónica y Automática': 'Ingeniaritza Elektronikoa eta Automatikoa',
    'Ingeniería en Diseño Industrial y Desarrollo de Producto': 'Diseinu Industrialeko eta Produktu Garapeneko Ingeniaritza',
    'Ingeniería Informática': 'Informatika Ingeniaritza',
    'Ingeniería Mecánica': 'Ingeniaritza Mekanikoa',
    'Ingeniería Mecatrónica': 'Ingeniaritza Mekatronikoa',
    'Ingeniería Química': 'Ingeniaritza Kimikoa',
    'Lenguas Modernas': 'Hizkuntza Modernoak',
    'Magisterio en Educación Infantil': 'Haur Hezkuntzako Irakasletza',
    'Magisterio en Educación Primaria': 'Lehen Hezkuntzako Irakasletza',
    'Marketing e Investigación de Mercados': 'Marketina eta Merkatu Ikerketa',
    'Matemáticas': 'Matematika',
    'Medicina': 'Medikuntza',
    'Nutrición Humana y Dietética': 'Giza Nutrizioa eta Dietetika',
    'Odontología': 'Odontologia',
    'Óptica y Optometría': 'Optika eta Optometria',
    'Periodismo': 'Kazetaritza',
    'Psicología': 'Psikologia',
    'Química': 'Kimika',
    'Relaciones Laborales y Recursos Humanos': 'Lan Harremanak eta Giza Baliabideak',
    'Terapia Ocupacional': 'Terapia Okupazionala',
    'Trabajo Social': 'Gizarte Lana',
    'Veterinaria': 'Albaitaritza',
    'Programa conjunto Derecho y ADE (DADE)': 'Zuzenbidea + Enpresen Administrazioa eta Zuzendaritza (programa bateratua, DADE)',
    'Programa conjunto de Filología Hispánica y Estudios Clásicos': 'Filologia Hispanikoa + Ikasketa Klasikoak (programa bateratua)',
    'Programa conjunto Física y Matemáticas - FisMat': 'Fisika + Matematika (programa bateratua, FisMat)',
    'Programa conjunto Matemáticas e Ingeniería Informática': 'Matematika + Informatika Ingeniaritza (programa bateratua)',
    'Programa conjunto Ingeniería Mecatrónica e Ingeniería de Organización Industrial':
        'Ingeniaritza Mekatronikoa + Antolakuntza Industrialeko Ingeniaritza (programa bateratua)',
    'Programa conjunto Nutrición Humana y Dietética y Ciencias de la Actividad Física y del Deporte':
        'Giza Nutrizioa eta Dietetika + Jarduera Fisikoaren eta Kirolaren Zientziak (programa bateratua)',
    'Programa conjunto Ingeniería Informática y Administración y Dirección de Empresas':
        'Informatika Ingeniaritza + Enpresen Administrazioa eta Zuzendaritza (programa bateratua)',
}
RAMA = {'AH': 1, 'C': 2, 'CS': 3, 'SJ': 4, 'IA': 5}
MOD = {'PRESENCIAL': ('aurrez aurrekoa', 'presencial'), 'VIRTUAL': ('birtuala', 'virtual')}


def J(fn):
    return json.load(open(os.path.join(HERE, fn)))


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', s)


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '_', s).strip('_')


def main():
    cuts = J('ebakiak.json')
    hw = J('haztapenak_2627.json')
    wbase = {}  # izena campus-kodea gabe → (izena, datuak)
    for k, v in hw.items():
        wbase.setdefault(norm(re.sub(r'\s*\([HLATZ ,.]+\)\s*$', '', k)), []).append((re.sub(r'\s*\([HLATZ ,.]+\)\s*$', '', k), v))
    # urte zaharrak 2026ko izenera
    hist = {}
    for y in YEARS:
        for k, v in cuts[str(y)].items():
            if k == '_nocut':
                continue
            k2 = k.split('|')[0] + '|' + OLD[k] if k in OLD else k
            hist.setdefault(k2, {})[str(y)] = v
    weights, wrow, degs, problems = {}, {}, [], []
    for k in cuts['2026']:
        if k == '_nocut' or k in EXCLUDE:
            continue
        camp, name = k.split('|')
        cc, cname = CAMPUS[camp]
        m = re.search(r'\(MODALIDAD (PRESENCIAL|VIRTUAL)\)$', name)
        base = re.sub(r'\s*\(MODALIDAD \w+\)$', '', name)
        cands = wbase.get(norm(WNAME.get(base, base)), [])
        cands = [(n, v) for n, v in cands if cc in v['campus']]
        if len(cands) != 1:
            problems.append((k, 'haztapena', [n for n, _ in cands]))
            continue
        wname, wv = cands[0]
        wkey = json.dumps(wv['w'], sort_keys=True)
        if wkey not in wrow:
            wrow[wkey] = 'R' + str(len(wrow) + 1)
            weights[wrow[wkey]] = wv['w']
        cas = CAS.get(wname, wname)
        eus = EUS[wname]
        if m:
            cas += f' (modalidad {MOD[m.group(1)][1]})'
            eus += f' ({MOD[m.group(1)][0]})'
        h = {}
        for y, v in sorted(hist.get(k, {}).items()):
            h[y] = {'p': None, 'c': v['c'], 'f': 'E' if v['ph'] == 'Ex' else ''}
        p = PLACES[camp].get(name)
        if p is None:
            problems.append((k, 'plazak', None))
        h['2026']['p'] = p
        g = {'key': slug(cc + '_' + cas), 'campus': {'eus': cname, 'cas': cname}, 'eus': eus, 'cas': cas,
             'w': [wrow[wkey]], 'rama': [RAMA[wv['rama']]], 'h': h}
        if base == 'INTERNATIONAL BUSINESS':
            g['req'] = {'eus': 'Ingelesa B2 egiaztatu behar da, ziurtagiri ofizial batekin.',
                        'cas': 'Hay que acreditar inglés B2 con un certificado oficial.'}
        notes = []
        if camp == 'LA ALMUNIA':
            notes.append(('Zentro atxikia (EUPLA, La Almuniako Udalak kudeatua): UZren prezio ofizialak gehi matrikula osagarria.',
                          'Centro adscrito (EUPLA, gestionado por el Ayuntamiento de La Almunia): precios oficiales de la UZ más una matrícula complementaria.'))
        if m and m.group(1) == 'VIRTUAL':
            notes.append(('Modalitate birtuala (online).', 'Modalidad virtual (en línea).'))
        if camp == 'TERUEL' and base == 'MEDICINA':
            notes.append(('Gradu berria 2026-27an: Teruelen ematen da, Zaragozako Medikuntza Fakultatearen kudeaketarekin.',
                          'Nuevo en 2026-27: se imparte en Teruel, gestionado por la Facultad de Medicina de Zaragoza.'))
        if notes:
            g['note'] = {'eus': ' '.join(a for a, _ in notes), 'cas': ' '.join(b for _, b in notes)}
        degs.append(g)
    unused = set(hist) - set(cuts['2026']) - EXCLUDE
    for u in sorted(unused):
        problems.append((u, 'urte zaharrak, 2026an ez', sorted(hist[u])))
    degs.sort(key=lambda g: (norm(g['cas']), g['campus']['cas']))
    pack = {
        'uni': {
            'code': 'unizar',
            'short': {'eus': 'Aragoi', 'cas': 'Aragón'},
            'pub': {'eus': 'Zaragozako Unibertsitateak', 'cas': 'la Universidad de Zaragoza'},
            'name': {'eus': 'Zaragozako Unibertsitatea (UZ)', 'cas': 'Universidad de Zaragoza (UZ)'},
            'comm': {'eus': 'Aragoi', 'cas': 'Aragón'},
            'max': 10,
            'src': {'cuts': 'https://academico.unizar.es/acceso-admision-grado/corte',
                    'weights': 'https://academico.unizar.es/acceso-admision-grado/ponder',
                    'prein': 'https://academico.unizar.es/acceso-admision-grado/admision/admis'},
            # LHko lehentasunik ez (lanbide-familia → adarra): onarpen-notaren arabera bakarrik (UZ onarpen-araudia, 6.3 art. (2025-06-25)); egiaztatua 2026-12-02
            'fpPrio': False,
            'fpSrc': 'https://academico.unizar.es/sites/academico/files/archivos/acceso/norma/acuerdoadm.pdf',
            'checked': '2026-12-02',
        },
        'weights': weights,
        'degrees': degs,
    }
    json.dump(pack, open(os.path.join(HERE, 'pack.json'), 'w'), ensure_ascii=False, indent=1)
    nh = sum(1 for g in degs if len(g['h']) == 1)
    print(f'{len(degs)} gradu, {len(weights)} haztapen-lerro; 2026 bakarrik: {nh}')
    for p in problems:
        print('  !', *p)


if __name__ == '__main__':
    main()
