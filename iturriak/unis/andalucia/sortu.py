#!/usr/bin/env python3
"""Andaluziako unibertsitate publikoen paketea (Distrito Único Andaluz, DUA) → pack.json.

Erabilera: python3 haztapenak.py && python3 lotura.py && python3 lh_adarrak.py && python3 sortu.py

Ebaki-notak: csv/nc_AAAA.csv (DUA, "Notas de corte de años anteriores", CSV esportazioa; ISO-8859-1, ';'). Errenkada bat
eskaera-kode (PETICION) bakoitzeko = gradu × zentro; "GENERAL" zutabea (kupo orokorra, lehen faseko azken adjudikazioa).
Balioak (DUAren legenda):
  "6,197 PREF"  batxilergokoentzat eta zikloa lehentasunezkoa dutenentzat → c (lehentasunik gabeko LHkoak atzetik doaz:
                aplikazioaren oharrak esaten du);
  "5,850 N.P."  batxilergokoentzat eta lehentasunezko zikloentzat 5; lehentasunik gabeko zikloentzat zifra hori → f "P";
  "5,000"       (atzizkirik gabe, edo ≤ 5) plaza libreak → "*".
Gakoa: PETICION kodea (urte guztietan egonkorra); kode berria bada, unibertsitate + zentro + izen normalizatua.
Plazak: CSVak ez ditu → p = None.
"""
import csv, io, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = ['2022', '2023', '2024', '2025', '2026']
UNI = {  # CSVko izena → (laburdura, hiri nagusia)
    'ALMERÍA': ('UAL', 'Almería'), 'CÁDIZ': ('UCA', 'Cádiz'), 'CÓRDOBA': ('UCO', 'Córdoba'), 'GRANADA': ('UGR', 'Granada'),
    'HUELVA': ('UHU', 'Huelva'), 'JAÉN': ('UJA', 'Jaén'), 'MÁLAGA': ('UMA', 'Málaga'), 'P. OLAVIDE': ('UPO', 'Sevilla'),
    'SEVILLA': ('US', 'Sevilla'),
}
# zentroaren izenean dagoen hiria (lehen bat-etortzea)
TOWN_RE = [(r'ALGECIRAS|\(ALG\)|ETSIA', 'Algeciras'), (r'JEREZ', 'Jerez de la Frontera'), (r'LA LÍNEA', 'La Línea de la Concepción'),
           (r'BELMEZ', 'Belmez'), (r'CEUTA', 'Ceuta'), (r'MELILLA', 'Melilla'), (r'LINARES', 'Linares'), (r'ÚBEDA', 'Úbeda'),
           (r'RONDA', 'Ronda'), (r'ANTEQUERA', 'Antequera'), (r'OSUNA', 'Osuna')]
# hiria izenean ez dagoenean (UCAren campusak; UHUren ETSI La Rábidako campusean)
TOWN_CENTRE = {
    ('CÁDIZ', 'ESCUELA SUPERIOR DE INGENIERÍA'): 'Puerto Real', ('CÁDIZ', 'FACULTAD DE CIENCIAS'): 'Puerto Real',
    ('CÁDIZ', 'FACULTAD DE CIENCIAS DE LA EDUCACIÓN'): 'Puerto Real', ('CÁDIZ', 'FACULTAD DE CIENCIAS DEL MAR Y AMBIENTALES'): 'Puerto Real',
    ('CÁDIZ', 'ESCUELA DE INGENIERÍA NAVAL Y OCEÁNICA'): 'Puerto Real',
    ('CÁDIZ', 'ESCUELA DE INGENIERÍAS MARINA, NAÚTICA Y RADIOELÉCTRICA'): 'Puerto Real',
    ('CÁDIZ', 'FACULTAD DE DERECHO'): 'Jerez de la Frontera',
    ('HUELVA', 'ESCUELA TÉCNICA SUPERIOR DE INGENIERÍA'): 'Palos de la Frontera',
}
# CSVko izen normalizatua → haztapen-taulako izena (taulan izen desberdinarekin edo zatituta dagoenean)
WALIAS = {
    'energia ingenieria minerales recursos': 'Ingeniería en Recursos Energéticos y Mineros',
    'civil ingenieria + energia ingenieria minerales recursos': 'Ingeniería Civil + Ingeniería en Recursos Energéticos y Mineros',
    'electrica ingenieria + energia ingenieria minerales recursos': 'Ingeniería de Recursos Energéticos y Mineros + Ingeniería Eléctrica',
    'ingenieria minera': 'Ingeniería de Tecnologías Mineras',
    'ingenieria mecanica + ingenieria minera': 'Ingeniería Mecánica + Ingeniería en Explotación de Minas y Recursos Energéticos',
    'energias hidrogeno ingenieria renovables tecnologias': 'Ingeniería en Energías Renovables',
    'electrica ingenieria + energias hidrogeno ing renovables tecnologia': 'Ingeniería en Energías Renovables',
    'marina': 'Ingenieria Marina',
    'maritimo nautica transporte': 'Ingeniería Náutica y Transporte Marítimo',
    'logopedia + psicologia': 'Psicologia y Logopedia',
    'bioquimica + biotecnologia': 'Grado de Bioteconología + Grado de Bioquímica',  # BOJA 112: "Bioteconología" (sic)
    'derecho + giurisprudenza in laurea magistrale': 'Derecho y Laurea Magistrale in Giurisprudenza',
    'internacionales relaciones + interpretacion traduccion': 'Relaciones Internacionales + Traductores e Intérpretes (Alemán)',
}
# izen osoaren araberakoak (hizkuntza-aldaerek errenkada desberdina dutenean)
WALIAS_RAW = {
    'TRADUCCIÓN E INTERPRETACIÓN: FRANCES + RELACIONES INTERNACIONALES': 'Relaciones Internacionales + Traductores e Intérpretes (Francés)',
    'TRADUCCIÓN E INTERPRETACIÓN: FRANCÉS + RELACIONES INTERNACIONALES': 'Relaciones Internacionales + Traductores e Intérpretes (Francés)',
}
# taulan ez dauden graduak (izen berriak): ordezko errenkada eta oharra
WNOTE = {
    'energias hidrogeno ingenieria renovables tecnologias', 'electrica ingenieria + energias hidrogeno ing renovables tecnologia',
    'energia ingenieria minerales recursos', 'civil ingenieria + energia ingenieria minerales recursos',
    'electrica ingenieria + energia ingenieria minerales recursos', 'ingenieria minera', 'ingenieria mecanica + ingenieria minera',
}
# lotura.json-en ez dauden hiru gradu bikoitz (adarra: haztapen-taulatik)
LH_FALLBACK = {
    'ingenieria mecanica ingenieria electronica industrial y automatica': {'rama': [5]},
    'matematicas economia': {'rama': [2, 4], 'fpAll': True},
    'estadistica finanzas y contabilidad': {'rama': [2, 4], 'fpAll': True},
}
NUM = {'AYH': 1, 'C': 2, 'SD': 3, 'SYJ': 4, 'IYA': 5}
SMALL = {'y', 'e', 'de', 'del', 'la', 'las', 'los', 'el', 'en', 'para', 'con', 'a', 'o', 'u', 'al', 'sus', 'in', 'por', 'and'}
KEEP = {'II', 'PARS', 'UNIFI', 'UPO', 'UJA', 'UGR', '3D', 'RRHH', 'ADE'}


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def lplain(s):
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', plain(s)).split())


def part(s):
    s = re.sub(r'\*[^*]*\*', ' ', s)
    s = re.sub(r'^\s*grado (en|de) ', '', s.strip())
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\b(en|de|del|la|las|los|y|e|el|para)\b', ' ', s)
    return ' '.join(sorted(set(s.split())))


def wnorm(n):
    """Haztapen-taularekin lotzeko gakoa: azentu/parentesi/hizkuntza-aldaerarik gabe, "+" zatiak ordenatuta."""
    n = plain(n)
    n = re.sub(r'\([^)]*\)', ' ', n)
    n = re.sub(r'\b(cc\.?|ciencia)\s', 'ciencias ', n)
    n = n.replace('hum.', 'humanos').replace('rr publicas', 'relaciones publicas').replace('inv. de', 'investigacion de')
    n = n.replace('admon.', 'administracion').replace('admon', 'administracion')
    n = re.sub(r'(traduccion e interpretacion):? (aleman|frances|ingles|arabe|italiano)', r'\1', n)
    n = re.sub(r'\.? ?(formacion )?bilingue|- virtual|no presencial|: mencion en .*', ' ', n)
    return ' + '.join(sorted(part(p) for p in n.split('+') if part(p)))


def title(s):
    """Izen ofizialak (CSVan maiuskulaz) → letra larri/xeheak."""
    out = []
    for i, w in enumerate(s.split()):
        core = w.strip('().,:-*')
        if core.upper() in KEEP or re.fullmatch(r'\d+º?(-\d+º)?', core):
            out.append(w)
        elif i and core.lower() in SMALL:
            out.append(w.lower())
        else:
            out.append(w[:1].upper() + w[1:].lower())
    t = ' '.join(out)
    t = re.sub(r'\(([a-záéíóú])', lambda m: '(' + m.group(1), t)
    return t.replace('Naútica', 'Náutica').replace('Márketing', 'Marketing').replace('  ', ' ')


def val(v):
    m = re.fullmatch(r'(\d+,\d+)\s*(PREF|N\.P\.)?', v.strip())
    c = float(m.group(1).replace(',', '.'))
    if c <= 5:
        return {'p': None, 'c': None, 'f': '*'}
    return {'p': None, 'c': c, 'f': 'P' if m.group(2) == 'N.P.' else ''}


def read(y):
    rows = list(csv.reader(io.StringIO(open(os.path.join(HERE, 'csv', f'nc_{y}.csv'), encoding='latin-1').read()), delimiter=';'))
    assert rows[0][2:7] == ['PETICION', 'GRADO', 'CENTRO', 'ÁREA', 'GENERAL'], rows[0]
    return {r[2]: {'uni': r[1], 'n': r[3].strip(), 'centre': ' '.join(r[4].split()), 'area': r[5], 'v': r[6]} for r in rows[1:] if r[0] == y}


def main():
    E = {y: read(y) for y in YEARS}
    HZ = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    LH = json.load(open(os.path.join(HERE, 'lh_adarrak.json')))
    H = {}
    for r in sorted(HZ, key=lambda r: r['doc']):  # 2026ko akordio osagarria azkena: hark agintzen du
        H[wnorm(r['name'])] = r
    Hraw = {r['name']: r for r in HZ}
    byname = {y: {(d['uni'], d['centre'], lplain(d['n'])): c for c, d in E[y].items()} for y in YEARS}
    weights, wid, degrees, problems, used = {}, {}, [], [], set()

    def wrow(w):
        k = json.dumps(w, sort_keys=True)
        if k not in wid:
            wid[k] = f'R{len(wid) + 1}'
            weights[wid[k]] = w
        return wid[k]

    recs = []
    for code, d in E['2026'].items():
        short, town0 = UNI[d['uni']]
        town = next((t for rx, t in TOWN_RE if re.search(rx, d['centre'])), None) or TOWN_CENTRE.get((d['uni'], d['centre'])) or town0
        recs.append((code, d, short, town))
    dup = {}
    for code, d, short, town in recs:
        dup.setdefault((short, town, lplain(d['n'])), []).append(code)
    for code, d, short, town in sorted(recs, key=lambda x: (x[2], x[3], title(x[1]['n']))):
        wn = wnorm(d['n'])
        h = Hraw.get(WALIAS_RAW.get(d['n']) or WALIAS.get(wn)) or H.get(wn)
        if not h:
            problems.append(f'haztapenik ez: {code} {d["n"]} ({wn})')
            continue
        used.add(h['name'])
        hist = {}
        for y in YEARS:
            src = E[y].get(code)
            if not src:
                c = byname[y].get((d['uni'], d['centre'], lplain(d['n'])))
                src = E[y][c] if c else None
            if src:
                hist[y] = val(src['v'])
        lh = LH['grados'].get(lplain(d['n'])) or LH_FALLBACK.get(lplain(d['n']))
        if lh is None or 'rama' not in lh:  # izen bera bi adarretan: errenkadaren ÁREA
            lh = {'rama': [NUM[d['area']]]}
        disp = title(d['n'])
        camp = f'{short} · {town}'
        if len(dup[(short, town, lplain(d['n']))]) > 1:
            camp += ' · ' + title(re.sub(r'\s*\((ADS\.?|ADSCRITO)\)', '', d['centre']))
        deg = {'key': code, 'campus': {'eus': camp, 'cas': camp}, 'eus': disp, 'cas': disp, 'w': [wrow(h['w'])],
               'rama': lh['rama'], 'h': hist}
        if lh.get('fpAll'):
            deg['fpAll'] = True
        if lh.get('fpC'):
            deg['fpC'] = lh['fpC']
        notes_e, notes_c = [], []
        if re.search(r'\(ADS\.?\)|\(ADSCRITO\)', d['centre']):
            cen = title(re.sub(r'\s*\((ADS\.?|ADSCRITO)\)', '', d['centre']))
            notes_e.append(f'Zentro atxikia: {cen}.')
            notes_c.append(f'Centro adscrito: {cen}.')
        if wn in WNOTE:
            notes_e.append(f'Gradu hau ez dago DUAren haztapen-tauletan izen honekin; "{h["name"]}" errenkada erabiltzen da (balio berak dituzte energia eta meatzaritzako ingeniaritza guztiek).')
            notes_c.append(f'Este grado no figura con este nombre en las tablas de ponderación del DUA; se usa la fila "{h["name"]}" (todas las ingenierías de energía y minas tienen los mismos valores).')
        if notes_e:
            deg['note'] = {'eus': ' '.join(notes_e), 'cas': ' '.join(notes_c)}
        degrees.append(deg)
    if problems:
        sys.exit('\n'.join(problems))
    uni = {
        'code': 'andalucia',
        'short': {'eus': 'Andaluzia', 'cas': 'Andalucía'},
        'pub': {'eus': 'Andaluziako unibertsitate publikoek (DUA)', 'cas': 'las universidades públicas andaluzas (DUA)'},
        'name': {'eus': 'Andaluziako unibertsitate publikoak (Distrito Único Andaluz)', 'cas': 'Universidades públicas de Andalucía (Distrito Único Andaluz)'},
        'comm': {'eus': 'Andaluzia', 'cas': 'Andalucía'},
        # "indicará por orden de preferencia todas las titulaciones y centros" (procedimiento de admisión 2026-27): mugarik
        # ez; aplikazioak 30 onartzen ditu gehienez
        'max': 30,
        'src': {'cuts': 'https://www.juntadeandalucia.es/economiaconocimientoempresasyuniversidad/sguit/?q=grados&d=g_notas_corte.php',
                'weights': 'https://www.juntadeandalucia.es/boja/2025/192/BOJA25-192-00012-13165-01_00326763.pdf',
                'prein': 'https://www.juntadeandalucia.es/economiaconocimientoempresasyuniversidad/sguit/'},
        # LHko lehentasuna: graduaren adarrarekin lotutako titulua dutenak lehenik (DUAren 2017-03-22ko Akordioa, BOJA 81)
        'fpPrio': True,
        'fpSrc': 'https://www.juntadeandalucia.es/economiaconocimientoempresasyuniversidad/sguit/?q=grados&d=g_acceso_titulacion_top.php',
        'fpR': LH['fpR'],
        'mathOne': True,
        'checked': '2026-12-03',
    }
    json.dump({'uni': uni, 'weights': weights, 'degrees': degrees}, open(os.path.join(HERE, 'pack.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')
    print('erabili gabeko haztapen-errenkadak:', sorted({r['name'] for r in HZ} - used))
    for d in degrees:
        print(f"  {d['key']:6} {d['campus']['cas'][:34]:34} {d['cas'][:58]:58} {d['rama']}" + ' '.join(
            f" {y[2:]}:{'*' if v['f'] == '*' else v['c']}{v['f'] if v['f'] in 'P' else ''}" for y, v in d['h'].items()))


if __name__ == '__main__':
    main()
