"""Builds datuak.js from the transcribed cut-off CSVs (iturriak/tYYYY.csv)
and the weighting grid extracted from the EHU PDF (iturriak/param_raw.json)."""
import json, re, unicodedata, os, glob, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IT = os.path.join(ROOT, 'iturriak')

# ---------- subjects (canonical id, eus, cas) ----------
SUBJ = [
    ('musika_analisia', 'Musika Analisia II', 'Análisis Musical II'),
    ('arte_eszenikoak', 'Arte Eszenikoak II', 'Artes Escénicas II'),
    ('biologia', 'Biologia', 'Biología'),
    ('zientzia_orokorrak', 'Zientzia Orokorrak', 'Ciencias Generales'),
    ('marrazketa_artistikoa', 'Marrazketa Artistikoa II', 'Dibujo Artístico II'),
    ('marrazketa_teknikoa', 'Marrazketa Teknikoa II', 'Dibujo Técnico II'),
    ('diseinua', 'Diseinua', 'Diseño'),
    ('enpresa', 'Enpresa eta Negozio Ereduen Diseinua', 'Empresa y Diseño de Modelos de Negocio'),
    ('fisika', 'Fisika', 'Física'),
    ('oinarri_artistikoak', 'Oinarri Artistikoak', 'Fundamentos Artísticos'),
    ('geografia', 'Geografia', 'Geografía'),
    ('geologia', 'Geologia eta Ingurumen Zientziak', 'Geología y Ciencias Ambientales'),
    ('greziera', 'Greziera II', 'Griego II'),
    ('espainiako_historia', 'Espainiako Historia', 'Historia de España'),
    ('filosofiaren_historia', 'Filosofiaren Historia', 'Historia de la Filosofía'),
    ('musika_historia', 'Musikaren eta Dantzaren Historia', 'Historia de la Música y de la Danza'),
    ('artearen_historia', 'Artearen Historia', 'Historia del Arte'),
    ('ingelesa', 'Ingelesa II', 'Inglés II'),
    ('latina', 'Latina II', 'Latín II'),
    ('gaztelania', 'Gaztelania eta Literatura II', 'Lengua Castellana y Literatura II'),
    ('euskara', 'Euskara eta Literatura II', 'Lengua Vasca y Literatura II'),
    ('literatura_dramatikoa', 'Literatura Dramatikoa', 'Literatura Dramática'),
    ('matematika', 'Matematika II', 'Matemáticas II'),
    ('mate_gz', 'Gizarte Zientziei Aplikatutako Matematika II', 'Matemáticas Aplicadas a las CC. Sociales II'),
    ('mugimenduak', 'Mugimendu Kultural eta Artistikoak', 'Movimientos Culturales y Artísticos'),
    ('kimika', 'Kimika', 'Química'),
    ('atzerri2', 'Bigarren Atzerriko Hizkuntza II', 'Segunda Lengua Extranjera II'),
    ('teknika_grafikoak', 'Adierazpen Grafiko-Plastikoko Teknikak', 'Técnicas de Expresión Gráfico-Plásticas'),
    ('teknologia', 'Teknologia eta Ingeniaritza II', 'Tecnología e Ingeniería II'),
    ('atzerri1', 'Lehen Atzerriko Hizkuntza II (edozein)', 'Primera Lengua Extranjera II (cualquiera)'),
    # EHUk haztatzen ez dituenak (beste unibertsitate batzuen paketeetarako)
    ('marrazketa_teknikoa_ap', 'Arte Plastikoei eta Diseinuari Aplikatutako Marrazketa Teknikoa II', 'Dibujo Técnico Aplicado a las Artes Plásticas y al Diseño II'),
    ('korua', 'Korua eta Ahots Teknika II', 'Coro y Técnica Vocal II'),
]

def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', s)

HEAD = {  # normalized PDF header prefix -> subject id
    'analisismusical': 'musika_analisia', 'artesescenicas': 'arte_eszenikoak', 'biologia': 'biologia',
    'blologia': 'biologia', 'cienciasgenerales': 'zientzia_orokorrak', 'dibujoartistico': 'marrazketa_artistikoa',
    'dibujotecnico': 'marrazketa_teknikoa', 'diseno': 'diseinua', 'empresaydiseno': 'enpresa', 'fisica': 'fisika',
    'fundamentosartisticos': 'oinarri_artistikoak', 'geografia': 'geografia', 'geologiaycienciasambientales': 'geologia',
    'griego': 'greziera', 'historiadeespana': 'espainiako_historia', 'historiadelafilosofia': 'filosofiaren_historia',
    'historiadelamusica': 'musika_historia', 'historiadelarte': 'artearen_historia', 'ingles': 'ingelesa',
    'latin': 'latina', 'lenguacastellana': 'gaztelania', 'lenguavasca': 'euskara', 'literaturadramatica': 'literatura_dramatikoa',
    'matematicasaplicadas': 'mate_gz', 'matematicas': 'matematika', 'movimientosculturales': 'mugimenduak',
    'quimica': 'kimika', 'segundalengua': 'atzerri2', 'tecnicasdeexpresion': 'teknika_grafikoak',
    'tecnologiaeingenieria': 'teknologia', 'primeralenguaextranjera': 'atzerri1',
}

def subj_of(h):
    n = norm(h)
    for k in sorted(HEAD, key=len, reverse=True):
        if n.startswith(k):
            return HEAD[k]
    raise SystemExit('unknown header: ' + h)

# ---------- weighting rows ----------
raw = json.load(open(os.path.join(IT, 'param_raw.json')))
ROWNAME = {  # normalized PDF row name -> weighting id
    'arte': 'ARTE', 'conservacionyrestauraciondebienesculturales': 'CONSERVACION', 'creacionydiseno': 'CREACION',
    'estudiosingleses': 'INGLESES', 'estudiosvascos': 'VASCOS', 'filologia': 'FILOLOGIA', 'filosofia': 'FILOSOFIA',
    'historia': 'HISTORIA', 'historiadelarte': 'HARTE', 'traduccioneinterpretacion': 'TRADUCCION',
    'biologia': 'BIOLOGIA', 'bioquimicaybiologiamolecular': 'BIOQUIMICA', 'biotecnologia': 'BIOTECNOLOGIA',
    'cienciatecnologiadelosalimentos': 'ALIMENTOS', 'cienciasambientales': 'AMBIENTALES', 'fisica': 'FISICA',
    'geologia': 'GEOLOGIA', 'matematicas': 'MATEMATICAS', 'quimica': 'QUIMICA', 'enfermeria': 'ENFERMERIA',
    'farmacia': 'FARMACIA', 'fisioterapia': 'FISIOTERAPIA', 'logopedia': 'LOGOPEDIA', 'medicina': 'MEDICINA',
    'nutricionhumanaydietetica': 'NUTRICION', 'odontologia': 'ODONTOLOGIA', 'psicologia': 'PSICOLOGIA',
    'administracionydirecciondeempresas': 'ADE', 'antropologiasocial': 'ANTROPOLOGIA',
    'cienciapoliticaygestionpublica': 'POLITICA', 'cienciasdelaactividadfisicaydeldeporte': 'CAFD',
    'criminologia': 'CRIMINOLOGIA', 'comunicacionaudiovisual': 'AUDIOVISUAL', 'derecho': 'DERECHO',
    'economia': 'ECONOMIA', 'educacioninfantil': 'INFANTIL', 'educacionprimaria': 'PRIMARIA',
    'educacionsocial': 'EDSOCIAL', 'geografiayordenaciondelterritorio': 'GEOGRAFIA', 'gestiondenegocios': 'NEGOCIOS',
    'marketing': 'MARKETING', 'pedagogia': 'PEDAGOGIA', 'periodismo': 'PERIODISMO',
    'publicidadyrelacionespublicas': 'PUBLICIDAD', 'relacioneslaboralesyrecursoshumanos': 'RRLL',
    'sociologia': 'SOCIOLOGIA', 'trabajosocial': 'TRABAJOSOCIAL', 'arquitecturatecnica': 'ARQTEC',
    'fundamentosdearquitectura': 'ARQFUND', 'ingenieriaambiental': 'INGAMBIENTAL', 'ingenieriabiomedica': 'INGBIOMED',
    'ingenieriacivil': 'INGCIVIL', 'ingenieriadeenergiasrenovables': 'INGRENOV', 'ingenieriaelectrica': 'INGELECTRICA',
    'ngenieriaelectronica': 'INGELECTRONICA', 'ingenieriaelectronicaindustrialyautomatica': 'INGELECIND',
    'ingenieriaenautomocion': 'INGAUTO', 'ingenieriaendigitalizacionindustrialyciberseguridad': 'INGCIBER',
    'ingenieriaenorganizacionindustrial': 'INGORG', 'ingenieriaentecnologiadetelecomunicacion': 'INGTELECO',
    'ingenieriaentecnologiaindustrial': 'INGTECIND', 'ingenieriainformatica': 'INGINFORMATICA',
    'ingenieriainformaticadegestionysistemasdeinformacion': 'INGINFGEST', 'ingenieriamecanica': 'INGMECANICA',
    'ingenieriaquimica': 'INGQUIMICA', 'ingenieriaquimicaindustrial': 'INGQUIMIND',
    'inteligenciaartificial': 'IA', 'maquinasymantenimientonaval': 'NAVAL', 'nauticaytransportemaritimo': 'NAUTICA',
}
# Engineering page: "Bachillerato prioritario: Ciencias y Tecnología" SI/NO, read from the PDF image.
PRIO_NO = {'ARQFUND', 'INGELECTRONICA', 'INGINFORMATICA', 'INGQUIMICA', 'IA'}

W = {}
for name, v in raw.items():
    n = norm(name)
    if n not in ROWNAME:
        raise SystemExit('unmapped row ' + name)
    rid = ROWNAME[n]
    cells = {}
    for h, val in v['cells'].items():
        if val < 175: cells[subj_of(h)] = 0.2
        elif val < 235: cells[subj_of(h)] = 0.1
    prio = v['page'] == 5 and rid not in PRIO_NO
    W[rid] = {'w': cells, 'prio': prio, 'rama': v['page']}  # PDF page = branch of knowledge (1 Arte-Hum … 5 Ing-Arq)
assert len(W) == 69, len(W)

# ---------- degrees ----------
# key: (eus, cas, [weight rows])
DEG = {
 'ade': ('Enpresen Administrazio eta Zuzendaritza', 'Administración y Dirección de Empresas', ['ADE']),
 'ade_kudinf': ('Gradu bikoitza: ADE + Kudeaketaren eta Informazio Sistemen Informatikaren Ingeniaritza', 'Doble grado: ADE + Ingeniería Informática de Gestión y Sistemas de Información', ['ADE', 'INGINFGEST']),
 'farm_gnd': ('Gradu bikoitza: Farmazia + Giza Nutrizioa eta Dietetika', 'Doble grado: Farmacia + Nutrición Humana y Dietética', ['FARMACIA', 'NUTRICION']),
 'ingmek_ade': ('Gradu bikoitza: Ingeniaritza Mekanikoa + ADE', 'Doble grado: Ingeniería Mecánica + ADE', ['INGMECANICA', 'ADE']),
 'ingmek_indelek': ('Gradu bikoitza: Ingeniaritza Mekanikoa + Industria Elektronikaren eta Automatikaren Ingeniaritza', 'Doble grado: Ingeniería Mecánica + Ingeniería Electrónica Industrial y Automática', ['INGMECANICA', 'INGELECIND']),
 'artehist': ('Artearen Historia', 'Historia del Arte', ['HARTE']),
 'automobil': ('Automobilgintzaren Ingeniaritza', 'Ingeniería en Automoción', ['INGAUTO']),
 'elikagai': ('Elikagaien Zientzia eta Teknologia', 'Ciencia y Tecnología de los Alimentos', ['ALIMENTOS']),
 'erizaintza': ('Erizaintza', 'Enfermería', ['ENFERMERIA']),
 'euskal': ('Euskal Ikasketak', 'Estudios Vascos', ['VASCOS']),
 'farmazia': ('Farmazia', 'Farmacia', ['FARMACIA']),
 'filologia': ('Filologia', 'Filología', ['FILOLOGIA']),
 'geografia': ('Geografia eta Lurralde Antolakuntza', 'Geografía y Ordenación del Territorio', ['GEOGRAFIA']),
 'gnd': ('Giza Nutrizioa eta Dietetika', 'Nutrición Humana y Dietética', ['NUTRICION']),
 'gizlang': ('Gizarte Langintza', 'Trabajo Social', ['TRABAJOSOCIAL']),
 'hh_eus': ('Haur Hezkuntza (euskara)', 'Educación Infantil (euskera)', ['INFANTIL']),
 'hh_hiru': ('Haur Hezkuntza (hirueleduna)', 'Educación Infantil (trilingüe)', ['INFANTIL']),
 'historia': ('Historia', 'Historia', ['HISTORIA']),
 'indelek': ('Industria Elektronikaren eta Automatikaren Ingeniaritza', 'Ingeniería Electrónica Industrial y Automática', ['INGELECIND']),
 'indkim': ('Industria Kimikaren Ingeniaritza', 'Ingeniería Química Industrial', ['INGQUIMIND']),
 'ingeles': ('Ingeles Ikasketak', 'Estudios Ingleses', ['INGLESES']),
 'ingmek': ('Ingeniaritza Mekanikoa', 'Ingeniería Mecánica', ['INGMECANICA']),
 'ingurumen_z': ('Ingurumen Zientziak', 'Ciencias Ambientales', ['AMBIENTALES']),
 'itzulp': ('Itzulpengintza eta Interpretazioa', 'Traducción e Interpretación', ['TRADUCCION']),
 'jfkz': ('Jarduera Fisikoaren eta Kirolaren Zientziak', 'Ciencias de la Actividad Física y del Deporte', ['CAFD']),
 'kudinf': ('Kudeaketaren eta Informazio Sistemen Informatikaren Ingeniaritza', 'Ingeniería Informática de Gestión y Sistemas de Información', ['INGINFGEST']),
 'lh_hiru': ('Lehen Hezkuntza (hirueleduna)', 'Educación Primaria (trilingüe)', ['PRIMARIA']),
 'lh_eus': ('Lehen Hezkuntza (euskara)', 'Educación Primaria (euskera)', ['PRIMARIA']),
 'ade_zuzen': ('Gradu bikoitza: ADE + Zuzenbidea', 'Doble grado: ADE + Derecho', ['ADE', 'DERECHO']),
 'ingzibil_arktek': ('Gradu bikoitza: Ingeniaritza Zibila + Arkitektura Teknikoa', 'Doble grado: Ingeniería Civil + Arquitectura Técnica', ['INGCIVIL', 'ARQTEC']),
 'lh_hh': ('Gradu bikoitza: Lehen Hezkuntza + Haur Hezkuntza', 'Doble grado: Educación Primaria + Educación Infantil', ['PRIMARIA', 'INFANTIL']),
 'adimen': ('Adimen Artifiziala', 'Inteligencia Artificial', ['IA']),
 'arktek': ('Arkitektura Teknikoa', 'Arquitectura Técnica', ['ARQTEC']),
 'arkoin': ('Arkitekturaren Oinarriak', 'Fundamentos de Arquitectura', ['ARQFUND']),
 'energia': ('Energia Berriztagarrietako Ingeniaritza', 'Ingeniería de Energías Renovables', ['INGRENOV']),
 'filosofia': ('Filosofia', 'Filosofía', ['FILOSOFIA']),
 'antropologia': ('Gizarte Antropologia', 'Antropología Social', ['ANTROPOLOGIA']),
 'gizhez': ('Gizarte Hezkuntza', 'Educación Social', ['EDSOCIAL']),
 'informatika': ('Informatikaren Ingeniaritza', 'Ingeniería Informática', ['INGINFORMATICA']),
 'ingelektriko': ('Ingeniaritza Elektrikoa', 'Ingeniería Eléctrica', ['INGELECTRICA']),
 'ingzibil': ('Ingeniaritza Zibila', 'Ingeniería Civil', ['INGCIVIL']),
 'kimika': ('Kimika', 'Química', ['QUIMICA']),
 'krimino': ('Kriminologia', 'Criminología', ['CRIMINOLOGIA']),
 'logopedia': ('Logopedia', 'Logopedia', ['LOGOPEDIA']),
 'pedagogia': ('Pedagogia', 'Pedagogía', ['PEDAGOGIA']),
 'psikologia': ('Psikologia', 'Psicología', ['PSICOLOGIA']),
 'zuzenbide': ('Zuzenbidea', 'Derecho', ['DERECHO']),
 'bus_econ': ('Double Bachelor’s Degree in Business and Economics (ingelesez)', 'Double Bachelor’s Degree in Business and Economics (en inglés)', ['ADE', 'ECONOMIA']),
 'fisika_ingelektron': ('Gradu bikoitza: Fisika + Ingeniaritza Elektronikoa', 'Doble grado: Física + Ingeniería Electrónica', ['FISICA', 'INGELECTRONICA']),
 'ikusentz_kazet': ('Gradu bikoitza: Ikus-entzunezko Komunikazioa + Kazetaritza', 'Doble grado: Comunicación Audiovisual + Periodismo', ['AUDIOVISUAL', 'PERIODISMO']),
 'kazet_publi': ('Gradu bikoitza: Kazetaritza + Publizitatea eta Harreman Publikoak', 'Doble grado: Periodismo + Publicidad y Relaciones Públicas', ['PERIODISMO', 'PUBLICIDAD']),
 'negkud_lanharr': ('Gradu bikoitza: Negozioen Kudeaketa + Lan Harremanak eta Giza Baliabideak', 'Doble grado: Gestión de Negocios + Relaciones Laborales y RR. HH.', ['NEGOCIOS', 'RRLL']),
 'poli_sozio': ('Gradu bikoitza: Politika Zientzia eta Kudeaketa Publikoa + Soziologia', 'Doble grado: Ciencia Política y Gestión Pública + Sociología', ['POLITICA', 'SOCIOLOGIA']),
 'arte': ('Artea', 'Arte', ['ARTE']),
 'biokimika': ('Biokimika eta Biologia Molekularra', 'Bioquímica y Biología Molecular', ['BIOQUIMICA']),
 'biologia': ('Biologia', 'Biología', ['BIOLOGIA']),
 'biomed_eng': ('Biomedical Engineering (ingelesez)', 'Biomedical Engineering (en inglés)', ['INGBIOMED']),
 'bioteknologia': ('Bioteknologia', 'Biotecnología', ['BIOTECNOLOGIA']),
 'ekonomia': ('Ekonomia', 'Economía', ['ECONOMIA']),
 'fisika': ('Fisika', 'Física', ['FISICA']),
 'fisioterapia': ('Fisioterapia', 'Fisioterapia', ['FISIOTERAPIA']),
 'geologia': ('Geologia', 'Geología', ['GEOLOGIA']),
 'ikusentz': ('Ikus-entzunezko Komunikazioa', 'Comunicación Audiovisual', ['AUDIOVISUAL']),
 'indantol': ('Industria Antolakuntzaren Ingeniaritza', 'Ingeniería en Organización Industrial', ['INGORG']),
 'indteknol': ('Industria Teknologiaren Ingeniaritza', 'Ingeniería en Tecnología Industrial', ['INGTECIND']),
 'zibersegurtasuna': ('Industriari Aplikatutako Zibersegurtasunaren Ingeniaritza', 'Ingeniería en Ciberseguridad aplicada a la Industria', ['INGCIBER']),
 'ingelektron': ('Ingeniaritza Elektronikoa', 'Ingeniería Electrónica', ['INGELECTRONICA']),
 'ingkimiko': ('Ingeniaritza Kimikoa', 'Ingeniería Química', ['INGQUIMICA']),
 'ingurumen_ing': ('Ingurumen Ingeniaritza', 'Ingeniería Ambiental', ['INGAMBIENTAL']),
 'itsas_makineria': ('Itsasontzien Makineria eta Mantentze Lanak (lehen: Itsasketa)', 'Máquinas y Mantenimiento Naval (antes: Marina)', ['NAVAL']),
 'kazetaritza': ('Kazetaritza', 'Periodismo', ['PERIODISMO']),
 'kultura_ondare': ('Kultura Ondarearen Kontserbazioa eta Zaharberritzea', 'Conservación y Restauración de Bienes Culturales', ['CONSERVACION']),
 'lanharr': ('Lan Harremanak eta Giza Baliabideak', 'Relaciones Laborales y Recursos Humanos', ['RRLL']),
 'marketing': ('Marketina', 'Marketing', ['MARKETING']),
 'matematika': ('Matematika', 'Matemáticas', ['MATEMATICAS']),
 'medikuntza': ('Medikuntza (gaztelania)', 'Medicina (castellano)', ['MEDICINA']),
 'medikuntza_eus': ('Medikuntza (euskara)', 'Medicina (euskera)', ['MEDICINA']),
 'nautika': ('Nautika eta Itsas Garraioa', 'Náutica y Transporte Marítimo', ['NAUTICA']),
 'negkud': ('Negozioen Kudeaketa', 'Gestión de Negocios', ['NEGOCIOS']),
 'odontologia': ('Odontologia', 'Odontología', ['ODONTOLOGIA']),
 'politika': ('Politika Zientzia eta Kudeaketa Publikoa', 'Ciencia Política y Gestión Pública', ['POLITICA']),
 'publizitatea': ('Publizitatea eta Harreman Publikoak', 'Publicidad y Relaciones Públicas', ['PUBLICIDAD']),
 'sorkuntza': ('Sorkuntza eta Diseinua', 'Creación y Diseño', ['CREACION']),
 'soziologia': ('Soziologia', 'Sociología', ['SOCIOLOGIA']),
 'teleko': ('Telekomunikazio Teknologiaren Ingeniaritza', 'Ingeniería en Tecnología de Telecomunicación', ['INGTELECO']),
}
ALIAS = {'itsasketa': 'itsas_makineria'}  # Itsasketa (2022-2025) -> renamed degree in 2026
NOTE = {
    ('G', 'ingmek_indelek'): {'eus': '2026ko PDFan “Ingeniaritza Mekanikoa + ADE” izenarekin agertzen da (ziurrenik akatsa).',
                              'cas': 'En el PDF de 2026 aparece como «Ingeniería Mecánica + ADE» (probable errata).'},
    ('B', 'itsas_makineria'): {'eus': '2022–2025: Itsasketako Gradua (60 plaza). 2026tik aurrera izen eta plaza berriekin.',
                               'cas': '2022–2025: Grado en Marina (60 plazas). Desde 2026, con nuevo nombre y plazas.'},
}
CAMPUS = {'A': 'araba', 'G': 'gipuzkoa', 'B': 'bizkaia'}

hist = {}
for y in range(2022, 2027):
    for line in open(os.path.join(IT, f't{y}.csv')):
        c, k, places, v = line.rstrip('\n').split('|')
        k = ALIAS.get(k, k)
        if k == 'zerga':
            continue  # no longer offered
        v = v.strip()
        flag = 'E' if 'E' in v else ('*' if v == '*' else '')
        m = re.search(r'\d{1,2},\d{2,3}', v)
        cut = float(m.group().replace(',', '.')) if m else None
        if cut is not None and cut < 5: cut = 5.0
        hist.setdefault((c, k), {})[y] = {'p': int(places), 'c': cut, 'f': flag}

# EHU publishes each year's list twice (EUS and CAS). They agree except in these cells (checked 2026-12-01,
# row by row: CAS 2026 from its text layer, CAS 2022-2025 by OCR, every hit confirmed by eye on both images).
# We keep the higher value, so the simulator never makes a cut look easier than either document says.
DISAGREE = {
    ('A', 'lh_hiru', 2026): (9.840, 9.304),
    ('A', 'lh_eus', 2025): (9.488, 9.528),
    ('G', 'krimino', 2025): (10.169, 10.174),
    ('G', 'indelek', 2024): (6.024, 6.042),
}
for (c, k, y), (eu, es) in DISAGREE.items():
    h = hist[(c, k)][y]
    assert abs(h['c'] - eu) < 1e-9, (c, k, y, h)  # our CSV is the EUS transcription
    h['c'] = max(eu, es)
    h['d'] = [eu, es]

degrees = []
for (c, k), h in hist.items():
    if 2026 not in h:
        raise SystemExit(f'not offered in 2026: {c} {k}')
    eus, cas, rows = DEG[k]
    w = {}
    for r in rows:  # double degree: keep both tables, app takes the max NAG
        w[r] = W[r]['w']
    deg = {'id': f'{CAMPUS[c]}_{k}', 'uni': 'ehu', 'campus': CAMPUS[c], 'eus': eus, 'cas': cas, 'w': rows,
           'prio': any(W[r]['prio'] for r in rows),
           'rama': sorted({W[r]['rama'] for r in rows}),
           'h': {str(y): h[y] for y in sorted(h)}}
    if (c, k) in NOTE: deg['note'] = NOTE[(c, k)]
    degrees.append(deg)
degrees.sort(key=lambda d: (d['campus'], d['eus'].lower()))

# ---------- other universities: one data pack per university (iturriak/unis/<code>/pack.json) ----------
# Format and checks: iturriak/unis/README.md, tresnak/check_pack.py. Degree ids are '<code>_<key>' and
# weight rows '<code>:<ROW>', so they never collide with EHU's.
sys.path.insert(0, os.path.join(ROOT, 'tresnak'))
from check_pack import check as check_pack  # noqa: E402
UNIS = {'ehu': {'short': 'EHU', 'name': {'eus': 'Euskal Herriko Unibertsitatea (UPV/EHU)', 'cas': 'Universidad del País Vasco (UPV/EHU)'},
                'comm': {'eus': 'Euskadi', 'cas': 'Euskadi'}, 'max': 8,
                'src': {'cuts': 'https://www.ehu.eus/eu/web/unibertsitaterako-sarbidea/sarbideak/gutxieneko-notak',
                        'weights': 'https://www.ehu.eus/documents/d/unibertsitaterako-sarbidea/parametros2026_cast',
                        'prein': 'https://www.ehu.eus/es/web/unibertsitaterako-sarbidea/preguntas-frecuentes/preinscripcion'}}}
YEARS = [2022, 2023, 2024, 2025, 2026]
for pf in sorted(glob.glob(os.path.join(IT, 'unis', '*', 'pack.json'))):
    pack = json.load(open(pf))
    problems = check_pack(pack, {i for i, _, _ in SUBJ}, YEARS)
    if problems:
        raise SystemExit(f'{pf}:\n  - ' + '\n  - '.join(problems))
    u = pack['uni']; code = u['code']
    UNIS[code] = {k: u[k] for k in ('short', 'name', 'comm', 'max', 'src', 'checked', 'pub', 'fpPrio', 'fpSrc', 'fpR', 'mathOne', 'cutKind') if k in u}
    for row, w in pack['weights'].items():
        W[f'{code}:{row}'] = {'w': w, 'prio': False, 'rama': None}
    for d in pack['degrees']:
        deg = {'id': f"{code}_{d['key']}", 'uni': code, 'campus': d['campus'], 'eus': d['eus'], 'cas': d['cas'],
               'w': [f'{code}:{r}' for r in d['w']], 'prio': False, 'rama': sorted(d.get('rama', [])),
               'h': {y: {'p': v.get('p'), 'c': v.get('c') if v.get('f') != '*' else None, 'f': v.get('f', '')} for y, v in sorted(d['h'].items())}}
        if d.get('req'): deg['req'] = d['req']
        if d.get('note'): deg['note'] = d['note']
        if d.get('fpC'): deg['fpC'] = [str(c) for c in d['fpC']]
        if d.get('fpAll'): deg['fpAll'] = True
        if d.get('fin') is not None: deg['fin'] = d['fin']  # Valentzia: LAST urteko azken adjudikazioa
        degrees.append(deg)
    print('pack', code, len(pack['degrees']), 'degrees')

used = {s.removesuffix('@adm') for r in W.values() for s in r['w']}
CYC_EU = json.load(open('iturriak/fp/zikloak_eu.json'))
data = {
    'years': [2022, 2023, 2024, 2025, 2026],
    'subjects': [{'id': i, 'eus': e, 'cas': c} for i, e, c in SUBJ if i in used or i in ('gaztelania', 'euskara', 'ingelesa')],
    'weights': {k: v['w'] for k, v in W.items()},
    'degrees': degrees,
    'unis': UNIS,
    # FP / arts / sports cycles and their linked branches (EHU, 28.11.2018), from tresnak/fp_familiak.py
    # Basque names (fe, ne) from tresnak/zikloak_eu.py
    'cycles': [{'f': c['fam'], 'fe': CYC_EU['fam'][c['fam']], 'k': c['kind'], 'c': c['code'], 'p': c['plan'],
                'n': c['name'], 'ne': CYC_EU['name'][str(c['code'])], 'r': c['r']}
               for c in json.load(open('iturriak/fp/zikloak.json'))],
    'sources': {
        'cuts': 'https://www.ehu.eus/eu/web/unibertsitaterako-sarbidea/sarbideak/gutxieneko-notak',
        'weights': 'https://www.ehu.eus/documents/d/unibertsitaterako-sarbidea/parametros2026_cast',
        'guide': 'https://www.ehu.eus/documents/d/unibertsitaterako-sarbidea/guia-acceso-upv-ehu-26-27-eusk-pr3-dig',
        'cycles': 'https://www.ehu.eus/documents/38889400/40410507/ramas+conocimineto-familias-ciclos+superiores+28.11.2018.pdf/40382802-b236-cab5-6919-1e1c5babee28',
    },
}
out = os.path.join(ROOT, 'datuak.js')
with open(out, 'w') as f:
    f.write('// Sortua tresnak/build_data.py-rekin. Ez editatu eskuz.\n')
    f.write('window.EHU_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('degrees', len(degrees), 'subjects', len(data['subjects']), 'weights', len(W), 'bytes', os.path.getsize(out))
