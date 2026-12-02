"""Errioxako Unibertsitatea (UR) datu-paketea sortzen du: iturriak/unis/ur/pack.json.

Iturriak (karpeta honetan, ikus README.md):
- NotasCorte_YYYY_ZZ.pdf: "Notas de corte cupo general" (UR), 2024-25, 2025-26, 2026-27. Zutabeak: ekaineko deialdia
  hasierako nota | ekaineko deialdia zerrenden azken jaitsieraren ondoren | uztaileko deialdia (azken jaitsieraren ondoren).
  Erabiltzen dena: ekaineko deialdia, azken jaitsieraren ondoren (= azken onartuaren nota).
- Plazas_evolucion_2026_27.xlsx: plazen eskaintza urteka (transparentzia-ataria).
- haztapenak_2026_27.json ← haztapenak.py Parametros_ponderacion_2026_27.pdf ("De aplicación a partir del curso 2026-2027").

Exekutatu proiektuaren erroan: python3 iturriak/unis/ur/sortu.py
"""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CUTS = {2024: 'NotasCorte_2024_25.pdf', 2025: 'NotasCorte_2025_26.pdf', 2026: 'NotasCorte_2026_27.pdf'}
# plazak (Plazas_evolucion_2026_27.xlsx; berdinak 2024-2026, Erizaintza 120 eta Medikuntza berria izan ezik)
PLACES = {201: 150, 202: 50, 203: 50, 204: 25, 205: 75, 206: 150, 207: 25, 301: 120, 302: 30, 601: 25, 602: 25,
          603: 25, 604: 25, 701: 25, 702: 50, 703: 25, 801: 50, 802: 50, 803: 75, 804: 25, 805: 25}

LOG = {'eus': 'Logroño', 'cas': 'Logroño'}
# kodea | gakoa | adarra (1 Arte/Hum, 2 Zientziak, 3 Osasuna, 4 Gizarte/Lege, 5 Ingeniaritza; UR-ren gradu-orriak) | eus | haztapen-errenkada
D = [
    (201, 'ade', 4, 'Enpresen Administrazioa eta Zuzendaritza', 'Administración y Dirección de Empresas'),
    (202, 'derecho', 4, 'Zuzenbidea', 'Derecho'),
    (203, 'ts', 4, 'Gizarte Lana', 'Trabajo Social'),
    (204, 'rrll', 4, 'Lan Harremanak eta Giza Baliabideak', 'Relaciones Laborales y Recursos Humanos'),
    (205, 'inf', 4, 'Haur Hezkuntza', 'Educación Infantil'),
    (206, 'prim', 4, 'Lehen Hezkuntza', 'Educación Primaria'),
    (207, 'turismo', 4, 'Turismoa', 'Turismo'),
    (301, 'enf', 3, 'Erizaintza', 'Enfermería'),
    (302, 'med', 3, 'Medikuntza', 'Medicina'),
    (601, 'ingleses', 1, 'Ingeles Ikasketak', 'Estudios Ingleses'),
    (602, 'geohist', 1, 'Geografia eta Historia', 'Geografía e Historia'),
    (603, 'hispanica', 1, 'Hizkuntza eta Literatura Hispanikoa', 'Lengua y Literatura Hispánica'),
    (604, 'teclen', 1, 'Hizkuntzaren Teknologia', 'Tecnología del Lenguaje'),
    (701, 'mate', 2, 'Matematika', 'Matemáticas'),
    (702, 'kimika', 2, 'Kimika', 'Química'),
    (703, 'enologia', 2, 'Enologia', 'Enología'),
    (801, 'inform', 5, 'Ingeniaritza Informatikoa', 'Ingeniería Informática'),
    (802, 'agricola', 5, 'Nekazaritza Ingeniaritza', 'Ingeniería Agrícola'),
    (803, 'mecanica', 5, 'Ingeniaritza Mekanikoa', 'Ingeniería Mecánica'),
    (804, 'electrica', 5, 'Ingeniaritza Elektrikoa', 'Ingeniería Eléctrica'),
    (805, 'electronica', 5, 'Industria Elektronikaren eta Automatikaren Ingeniaritza', 'Ingeniería Electrónica Industrial y Automática'),
]
REQ = {
    604: {'eus': 'Ingelesa B2 (MCER), graduaren orriaren arabera.',
          'cas': 'Inglés B2 (MCER), según la web del grado.'},
}
NOTE_NO_EXTRA = {'eus': 'Ez da eskaintzen ezohiko onarpen-aldian (uztaila).',
                 'cas': 'No se oferta en el periodo extraordinario de admisión (julio).'}
NOTES = {301: NOTE_NO_EXTRA, 302: NOTE_NO_EXTRA}

ROW = re.compile(r'^\s*(\d{3}) ?G\s+Grado en (.+?)\s{2,}(\S+)\s+(\S+)\s+(\S+)\s*$')


def num(s):
    return float(s.replace(',', '.'))


def cuts(year):
    txt = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, CUTS[year]), '-'],
                         capture_output=True, text=True, check=True).stdout
    assert f'NOTAS DE CORTE CUPO GENERAL {year}-{year + 1}' in txt, year
    out = {}
    for line in txt.splitlines():
        m = ROW.match(line)
        if not m:
            continue
        code, name, ini, fin, jul = m.groups()
        code = int(code)
        if fin != 'SNC':        # ekaineko deialdia, azken jaitsieraren ondoren
            out[code] = {'c': num(fin), 'f': ''}
        elif re.match(r'^\d', jul):   # ohikoan denak onartuak; uztaileko (ezohiko) nota
            out[code] = {'c': num(jul), 'f': 'E'}
        else:                   # SNC: eskatzaile guztiak onartuak (5 nahikoa)
            out[code] = {'c': None, 'f': '*'}
        out[code]['name'] = name
    return out


def main():
    W = json.load(open(os.path.join(HERE, 'haztapenak_2026_27.json')))
    years = {y: cuts(y) for y in CUTS}
    codes = {c for y in years.values() for c in y}
    known = {d[0] for d in D}
    assert codes == known, (codes ^ known)
    degs = []
    for code, key, rama, eus, cas in D:
        assert cas in W, cas
        h = {}
        for y, rows in years.items():
            if code not in rows:
                continue
            r = rows[code]
            assert r['name'] == cas, (y, code, r['name'])
            h[str(y)] = {'p': PLACES[code], 'c': r['c'], 'f': r['f']}
        d = {'key': key, 'campus': LOG, 'eus': eus, 'cas': cas, 'w': [cas], 'rama': [rama], 'h': h}
        if code in REQ:
            d['req'] = REQ[code]
        if code in NOTES:
            d['note'] = NOTES[code]
        degs.append(d)
    pack = {
        'uni': {
            'code': 'ur',
            'short': {'eus': 'Errioxa', 'cas': 'La Rioja'},
            'pub': {'eus': 'Errioxako Unibertsitateak', 'cas': 'la Universidad de La Rioja'},
            'name': {'eus': 'Errioxako Unibertsitatea (UR)', 'cas': 'Universidad de La Rioja (UR)'},
            'comm': {'eus': 'Errioxa', 'cas': 'La Rioja'},
            'max': 7,
            'src': {
                'cuts': 'https://www.unirioja.es/administracion-y-servicios/oficina-de-estudiantes/calculo-de-la-nota-de-admision/',
                'weights': 'https://www.unirioja.es/administracion-y-servicios/oficina-de-estudiantes/calculo-de-la-nota-de-admision/',
                'prein': 'https://www.unirioja.es/administracion-y-servicios/oficina-de-estudiantes/solicitud-de-admision-a-grados/',
            },
            # LHko lehentasunik ez (lanbide-familia → adarra): onarpen-notaren arabera bakarrik (UR onarpen-araudia, 6.3 art. (2025-03-31, 2026-05-26ko aldaketarekin)); egiaztatua 2026-12-02
            'fpPrio': False,
            'fpSrc': 'https://unirioja.sharepoint.com/:b:/s/academica_publico/IQAmOc9JBz8EQaddAZghRjSzAUR15xMgyDipPcu3vA-tjro',
            'checked': '2026-12-02',
        },
        'weights': {k: W[k] for k in sorted(W)},
        'degrees': degs,
    }
    out = os.path.join(HERE, 'pack.json')
    with open(out, 'w') as f:
        json.dump(pack, f, ensure_ascii=False, indent=1)
    print(out, len(degs), 'gradu,', len(W), 'haztapen-errenkada')


if __name__ == '__main__':
    main()
