"""UPNA (Nafarroa) datu-paketea sortzen du: iturriak/unis/upna/pack.json.

Iturriak (karpeta honetan):
- NotasCorte_YYYY_ZZ.pdf: UPNAren urteko laburpena ("Notas de corte UPNA curso ..."), cupo general zutabea.
  2026-27: oraindik ez dago laburpenik → 10. zerrenda (2026-10-07), azkena.
- Anexoponderacion_2027_2028_cas.pdf → haztapenak_2027_2028_raw.json (pdftotext -bbox; testuko 0,1 / 0,2 balioak,
  orri bakoitza irudiarekin egiaztatua: gorria = 0,2).
- PlazasGrado_2026_2027_cas.pdf: plazak 2026-27 (programa internazionalen plazak gradu arruntetik kenduta).

Exekutatu proiektuaren erroan: python3 iturriak/unis/upna/sortu.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# PDFko ikasgaiaren izena → build_data.py-ko SUBJ id-a
SUBJ = {
    'Lengua Castellana y Literatura II': 'gaztelania', 'Lengua Vasca y Literatura II': 'euskara',
    'Historia de la Filosofía': 'filosofiaren_historia', 'Historia de España': 'espainiako_historia',
    'Lengua Extranjera II': 'atzerri1', 'Dibujo Artístico II': 'marrazketa_artistikoa',
    'Análisis Musical II': 'musika_analisia', 'Artes Escénicas II': 'arte_eszenikoak',
    'Matemáticas II': 'matematika', 'Matemáticas Aplicadas a las Ciencias Sociales II': 'mate_gz',
    'Latín II': 'latina', 'Ciencias Generales': 'zientzia_orokorrak',
    'Dibujo Técnico Aplicado Artes Plásticas y Diseño II': 'marrazketa_teknikoa_ap', 'Diseño': 'diseinua',
    'Fundamentos Artísticos': 'oinarri_artistikoak', 'Técnicas de Expresión Gráfico-plástica': 'teknika_grafikoak',
    'Coro y Técnica Vocal II': 'korua', 'Historia de la Música y de la Danza': 'musika_historia',
    'Literatura Dramática': 'literatura_dramatikoa', 'Biología': 'biologia', 'Dibujo Técnico II': 'marrazketa_teknikoa',
    'Física': 'fisika', 'Geología y Ciencias Ambientales': 'geologia', 'Química': 'kimika',
    'Tecnología e Ingeniería II': 'teknologia', 'Empresa y Diseño de Modelos de Negocio': 'enpresa',
    'Geografía': 'geografia', 'Griego II': 'greziera', 'Historia del Arte': 'artearen_historia',
    'Movimientos Culturales y Artísticos': 'mugimenduak',
}

# orria → zutabeen errenkada-izenak (PDFko ordenan)
COLS = {
    1: ['BIOTEC', 'CIENCIAS', 'CDATOS', 'AGRO', 'INNOV', 'DG_AGRO_INNOV', 'DG_CDATOS_ADE', 'DG_CDATOS_BIOTEC'],
    2: ['BIOMED', 'ELEC', 'DISMEC', 'INFORM', 'TELECO', 'INDUST', 'TERMICA', 'MECANICA', 'DG_TELECO_BIOMED'],
    3: ['ADE', 'ECON', 'DG_ADE_ECON', 'DG_ADE_DER', 'DG_CDATOS_ADE'],
    4: ['HISTORIA', 'SOCIO', 'TS', 'INF', 'PRIM', 'DG_INF_PRIM'],
    5: ['DERECHO', 'RRLL', 'DG_ADE_DER'],
    6: ['ENF', 'FISIO', 'MED', 'PSICO', 'CAFYD', 'DG_FISIO_CAFYD'],
}

PAM = {'eus': 'Iruñea', 'cas': 'Pamplona'}
TUD = {'eus': 'Tutera', 'cas': 'Tudela'}
TUD_PAM = {'eus': 'Tutera / Iruñea', 'cas': 'Tudela / Pamplona'}
INT_EU, INT_ES = ' (Nazioarteko Programa)', ' (Programa Internacional)'

# gakoa | errenkada | campus | adarra | eus | cas | plazak 2026 | ebaki-notak 2022..2026 ('-' = ez zegoen; '*' = ezohiko deialdia)
# Adarra: 1 Arte/Hum, 2 Zientziak, 3 Osasuna, 4 Gizarte/Lege, 5 Ingeniaritza (BOEko ikasketa-planak).
D = [
    ('econ', 'ECON', PAM, [4], 'Ekonomia', 'Economía', 65, '8.178 6.190 7.936 8.420 8.346'),
    ('ade', 'ADE', PAM, [4], 'Enpresen Administrazioa eta Zuzendaritza', 'Administración y Dirección de Empresas', 170, '9.300 8.374 9.011 8.700 8.846'),
    ('ade_int', 'ADE', PAM, [4], 'Enpresen Administrazioa eta Zuzendaritza' + INT_EU, 'Administración y Dirección de Empresas' + INT_ES, 25, '11.622 10.931 11.386 11.100 10.614'),
    ('dg_ade_econ_int', 'DG_ADE_ECON', PAM, [4], 'Enpresen Administrazioa eta Zuzendaritza eta Ekonomia (gradu bikoitza)' + INT_EU, 'Doble Grado en ADE y Economía' + INT_ES, 25, '11.997 11.376 11.722 10.547 11.744'),
    ('dg_ade_der', 'DG_ADE_DER', PAM, [4], 'Enpresen Administrazioa eta Zuzendaritza eta Zuzenbidea (gradu bikoitza)', 'Doble Grado en ADE y Derecho', 30, '10.108 11.215 11.307 10.940 10.949'),
    ('dg_ade_der_int', 'DG_ADE_DER', PAM, [4], 'Enpresen Administrazioa eta Zuzendaritza eta Zuzenbidea (gradu bikoitza)' + INT_EU, 'Doble Grado en ADE y Derecho' + INT_ES, 15, '11.892 11.809 11.329 10.972 11.008'),
    ('dg_cdatos_ade', 'DG_CDATOS_ADE', PAM, [2, 4], 'Datuen Zientzia eta Enpresen Administrazioa eta Zuzendaritza (gradu bikoitza)', 'Doble Grado en Ciencia de Datos y ADE', 10, '12.494 12.817 11.643 12.000 11.997'),
    ('derecho', 'DERECHO', PAM, [4], 'Zuzenbidea', 'Derecho', 100, '9.277 9.199 9.250 9.999 9.311'),
    ('rrll', 'RRLL', PAM, [4], 'Lan Harremanak eta Giza Baliabideak', 'Relaciones Laborales y Recursos Humanos', 60, '6.578 7.652 7.700 7.640 8.512'),
    ('inf', 'INF', PAM, [4], 'Haur Hezkuntzako Irakasletza', 'Maestro en Educación Infantil', 100, '8.970 8.863 8.580 8.590 9.196'),
    ('inf_int', 'INF', PAM, [4], 'Haur Hezkuntzako Irakasletza' + INT_EU, 'Maestro en Educación Infantil' + INT_ES, 10, '9.093 9.030 8.994 9.233 9.478'),
    ('prim', 'PRIM', PAM, [4], 'Lehen Hezkuntzako Irakasletza', 'Maestro en Educación Primaria', 150, '9.074 9.308 9.063 8.859 9.547'),
    ('prim_int', 'PRIM', PAM, [4], 'Lehen Hezkuntzako Irakasletza' + INT_EU, 'Maestro en Educación Primaria' + INT_ES, 35, '9.093 9.510 9.340 8.944 9.628'),
    ('dg_inf_prim', 'DG_INF_PRIM', PAM, [4], 'Haur Hezkuntzako eta Lehen Hezkuntzako Irakasletza (gradu bikoitza)', 'Doble Grado en Maestro en Ed. Infantil y en Ed. Primaria', 35, '11.100 11.278 11.234 9.832 10.936'),
    ('dg_inf_prim_int', 'DG_INF_PRIM', PAM, [4], 'Haur Hezkuntzako eta Lehen Hezkuntzako Irakasletza (gradu bikoitza)' + INT_EU, 'Doble Grado en Maestro en Ed. Infantil y en Ed. Primaria' + INT_ES, 15, '11.310 11.418 11.280 11.248 11.084'),
    ('socio', 'SOCIO', PAM, [4], 'Soziologia Aplikatua', 'Sociología Aplicada', 50, '5.065* 6.140* 5.343* 5.288* 8.639*'),
    ('ts', 'TS', PAM, [4], 'Gizarte Lana', 'Trabajo Social', 125, '5.946 7.339 6.910 6.710 7.706'),
    ('historia', 'HISTORIA', PAM, [1], 'Historia eta Ondarea', 'Historia y Patrimonio', 50, '9.100* 5.560* 7.454* 6.133 7.810'),
    ('biotec', 'BIOTEC', PAM, [2], 'Bioteknologia', 'Biotecnología', 45, '12.026 12.019 11.704 10.964 11.392'),
    ('ciencias', 'CIENCIAS', PAM, [2], 'Zientziak', 'Ciencias', 30, '9.742 6.929 8.741 6.540* 8.702'),
    ('cdatos', 'CDATOS', PAM, [2], 'Datuen Zientzia', 'Ciencia de Datos', 35, '11.781 11.630 11.589 10.060 9.836'),
    ('agro', 'AGRO', PAM, [5], 'Nekazaritzako Elikagaien eta Landa Ingurunearen Ingeniaritza', 'Ingeniería Agroalimentaria y del Medio Rural', 75, '10.005* 6.079 6.891 6.511 6.810'),
    ('innov', 'INNOV', PAM, [5], 'Elikagaien Prozesu eta Produktuen Berrikuntza', 'Innovación de Procesos y Productos Alimentarios', 40, '6.520* 5.992* 7.000 5.264* 6.436'),
    ('dg_agro_innov', 'DG_AGRO_INNOV', PAM, [5], 'Nekazaritzako Elikagaien eta Landa Ingurunearen Ingeniaritza eta Elikagaien Prozesu eta Produktuen Berrikuntza (gradu bikoitza)', 'Doble Grado en Ing. Agroalimentaria y del Medio Rural e Innovación de Procesos y Productos Alimentarios', 15, '7.869 9.488 7.059 6.590 7.060'),
    ('dg_cdatos_biotec', 'DG_CDATOS_BIOTEC', PAM, [2], 'Datuen Zientzia eta Bioteknologia (gradu bikoitza)', 'Doble Grado en Ciencia de Datos y Biotecnología', 10, '12.907 12.886 12.862 11.790 11.512'),
    ('biomed', 'BIOMED', PAM, [5], 'Ingeniaritza Biomedikoa', 'Ingeniería Biomédica', 35, '11.765 11.753 12.067 11.967 10.360'),
    ('indust', 'INDUST', PAM, [5], 'Industria Teknologien Ingeniaritza', 'Ingeniería en Tecnologías Industriales', 120, '5.190 8.760 9.078 8.650 9.069'),
    ('indust_int', 'INDUST', PAM, [5], 'Industria Teknologien Ingeniaritza' + INT_EU, 'Ingeniería en Tecnologías Industriales' + INT_ES, 45, '10.746 11.194 11.518 9.974 9.276'),
    ('mecanica', 'MECANICA', PAM, [5], 'Ingeniaritza Mekanikoa', 'Ingeniería Mecánica', 90, '6.146 7.321 7.760 8.154 8.540'),
    ('elec', 'ELEC', PAM, [5], 'Ingeniaritza Elektriko eta Elektronikoa', 'Ingeniería Eléctrica y Electrónica', 60, '5.370 5.826 7.710 7.541 7.735'),
    ('inform', 'INFORM', PAM, [5], 'Ingeniaritza Informatikoa', 'Ingeniería Informática', 110, '9.005 9.167 9.271 7.825 7.540'),
    ('teleco', 'TELECO', PAM, [5], 'Telekomunikazioaren Teknologien Ingeniaritza', 'Ingeniería en Tecnologías de Telecomunicación', 60, '6.375 6.199 7.880 7.790 7.000'),
    ('termica', 'TERMICA', PAM, [5], 'Ingeniaritza Termikoa (duala)', 'Ingeniería Térmica (dual)', 20, '- 9.740 7.875 7.920 7.600'),
    ('dismec', 'DISMEC', TUD, [5], 'Diseinu Mekanikoaren Ingeniaritza', 'Ingeniería en Diseño Mecánico', 50, '5.472* 5.630* 5.000* 5.381* 5.026*'),
    ('dg_teleco_biomed', 'DG_TELECO_BIOMED', PAM, [5], 'Telekomunikazioaren Teknologien Ingeniaritza eta Ingeniaritza Biomedikoa (gradu bikoitza)', 'Doble Grado en Ing. en Tecnologías de Telecomunicación e Ing. Biomédica', 15, '12.043 12.111 12.151 12.091 11.123'),
    ('enf', 'ENF', PAM, [3], 'Erizaintza', 'Enfermería', 110, '11.876 11.720 11.683 11.353 11.615'),
    ('fisio', 'FISIO', TUD, [3], 'Fisioterapia', 'Fisioterapia', 55, '9.900 10.310 10.600 10.462 10.530'),
    ('cafyd', 'CAFYD', PAM, [3], 'Jarduera Fisikoaren eta Kirolaren Zientziak', 'Ciencias de la Actividad Física y del Deporte', 50, '- 10.693 10.770 10.291 9.970'),
    ('dg_fisio_cafyd', 'DG_FISIO_CAFYD', TUD_PAM, [3], 'Fisioterapia eta Jarduera Fisikoaren eta Kirolaren Zientziak (gradu bikoitza)', 'Doble Grado en Fisioterapia y CC. de la Actividad Física y del Deporte', 20, '- 10.943 11.616 11.610 10.970'),
    ('med', 'MED', PAM, [3], 'Medikuntza', 'Medicina', 75, '12.977 12.947 12.842 12.715 12.683'),
    ('psico', 'PSICO', PAM, [3], 'Psikologia', 'Psicología', 60, '11.326 11.536 10.595 11.016 11.296'),
]

NOTES = {
    'dg_fisio_cafyd': {'eus': 'Lehen ikasturteak Tuteran.', 'cas': 'Los primeros cursos, en Tudela.'},
}


def weights():
    raw = json.load(open(os.path.join(HERE, 'haztapenak_2027_2028_raw.json')))
    W = {}
    for page in raw:
        names = COLS[page['page']]
        assert len(names) == len(page['cols']), (page['page'], page['cols'])
        for subj, vals in page['rows'].items():
            sid = SUBJ[subj]
            for ci, v in vals.items():
                row = W.setdefault(names[int(ci)], {})
                if sid in row and row[sid] != v:
                    raise SystemExit(f'{names[int(ci)]}: {sid} bi balio ({row[sid]} / {v})')
                row[sid] = v
    return W


def main():
    W = weights()
    degs = []
    for key, row, campus, rama, eus, cas, places, cuts in D:
        assert row in W, row
        h = {}
        for y, c in zip(range(2022, 2027), cuts.split()):
            if c == '-':
                continue
            h[str(y)] = {'p': places if y == 2026 else None, 'c': float(c.rstrip('*')), 'f': 'E' if c.endswith('*') else ''}
        d = {'key': key, 'campus': campus, 'eus': eus, 'cas': cas, 'w': [row], 'rama': rama, 'h': h}
        if key in NOTES:
            d['note'] = NOTES[key]
        degs.append(d)
    pack = {
        'uni': {
            'code': 'upna', 'short': 'UPNA',
            'name': {'eus': 'Nafarroako Unibertsitate Publikoa (UPNA)', 'cas': 'Universidad Pública de Navarra (UPNA)'},
            'comm': {'eus': 'Nafarroa', 'cas': 'Navarra'},
            'max': 6,
            'src': {
                'cuts': 'https://www.unavarra.es/sites/estudios/acceso-y-admision/admision-en-estudios-de-grado/notas-de-corte-y-simulador.html',
                'weights': 'https://www2.unavarra.es/gesadj/Estudios/acceso_matricula/Anexoponderacion_2027_2028_cas.pdf',
                'prein': 'https://www.unavarra.es/sites/estudios/acceso-y-admision/admision-en-estudios-de-grado/haz-tu-preinscripcion.html',
            },
            # LHko lehentasunik ez (lanbide-familia → adarra): onarpen-notaren arabera bakarrik (UPNA, sarbide-bideak; Foru Agindua 114/2024); egiaztatua 2026-12-02
            'fpPrio': False,
            'fpSrc': 'https://www.unavarra.es/sites/estudios/acceso-y-admision/admision-en-estudios-de-grado/vias-de-acceso.html',
            'checked': '2026-12-01',
        },
        'weights': W,
        'degrees': degs,
    }
    out = os.path.join(HERE, 'pack.json')
    with open(out, 'w') as f:
        json.dump(pack, f, ensure_ascii=False, indent=1)
    print(out, len(degs), 'gradu,', len(W), 'haztapen-errenkada')


if __name__ == '__main__':
    main()
