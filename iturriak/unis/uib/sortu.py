#!/usr/bin/env python3
"""Illes Balears (UIB): pack.json sortzen du.

Erabilera: python3 lh_adarrak.py && python3 haztapenak.py && python3 prozesuak.py (sarea) && python3 sortu.py

Sarrerak:
  prozesuak.json      2024-2026: gradu bakoitzaren prozesu guztiak (kupo orokorra, "PAU i Cicles Formatius").
  html/wayback_2023-12-09.html  2023: orri nagusiaren kopia (Wayback Machine): "Nota de tall" = 2023-24ko azken
                      ohiko prozesua (irailean argitaratua).
  html/wayback_2023-06-02.html  2022: 2022-23ko azken ohiko prozesua (orri bera, ekainean).
  haztapenak.json, lh_adarrak.json, `G` taula (behean: izenak, haztapen-zutabea, plazak 2026-27, oharrak).
Ebaki-nota = ohiko deialdiko (JUN) azken prozesua (iraila; orri nagusiko "Nota de tall" bera). Ezohiko onarpen-deialdiko
(EXT) prozesuak ez dira kontuan hartzen: ohiko deialdian plazak bete gabe geratu ziren graduetan egiten dira.
Taldea (ordre de prelació general):
  A   batxilergoa + PAU edo adarrari atxikitako LH, ohiko deialdia (edo aurreko urteak) → ""
  A1  A + onarpen-proba gaindituta (Hezkuntza; Odontologia ADEMA 2025etik) → ""
  B, B1  berdin, PAUren ezohiko deialdia → "E" (ohikoko guztiak sartu ziren; c = ezohikoko azken onartua)
  C   adarrari atxiki gabeko LH (ohikoa) → "P" (lehentasuna zutenak guztiak sartu ziren; c = lehentasunik gabeko LH)
  E   batxilergoa PAUrik gabe, kasu bereziak → "*" (PAU/LH duten guztiak sartu ziren)
  taldea hutsik eta 5,000 → "*" (plazak bete gabe; itxaron-zerrendako guztiak sartu ziren)
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = ['2022', '2023', '2024', '2025', '2026']
# kodea → (izena gaztelaniaz, haztapen-zutabea, campusa, plazak 2026-27 (numerus clausus), aurreko kodeak, oharra, baldintza)
ADEMA = 'Zentro atxikia: Escola Universitària ADEMA (Palma).|Centro adscrito: Escola Universitària ADEMA (Palma).'
ENG = 'Ingelesez ematen da.|Impartido en inglés.'
EDU = ('UIBren onarpen-proba gainditu behar da (Educació Infantil eta Primària).|'
       'Hay que superar la prueba de admisión de la UIB (Educación Infantil y Primaria).')
G = {
    # Escola Politècnica Superior
    'matematiques-informatica_GMI2-P': ('Doble grado en Matemáticas e Ingeniería Informática', 'Enginyeria Informàtica i Matemàtiques', 'P', 10, ['matematiques-informatica_GMIN-P'], None, None),
    'matematiques-telematica_GMT5-P': ('Doble grado en Matemáticas e Ingeniería Telemática', 'Enginyeria Telemàtica i Matemàtiques', 'P', 7, ['matematiques-telematica_GMT3-P'], None, None),
    'edificacio_GEED-P': ('Edificación', 'Edificació', 'P', 60, [], None, None),
    'industrial_GEEI-P': ('Ingeniería Electrónica Industrial y Automática', 'Enginyeria Electrònica Industrial i Automàtica', 'P', 70, [], None, None),
    'cienciesagroalimentaries_GECA-P': ('Ingeniería en Ciencias Agroalimentarias', 'Enginyeria Agroalimentària i del Medi Rural', 'P', 45, ['agroalimentaria_GEAM-P'],
                                        'Ingeniaritza Agroelikagaia eta Landa Ingurunekoa gradu berritua; haztapenak izen zaharrarekin argitaratu dira.|'
                                        'Renovación del grado en Ingeniería Agroalimentaria y del Medio Rural; las ponderaciones se publican con el nombre antiguo.', None),
    'informatica_GIN3-P': ('Ingeniería Informática', 'Enginyeria Informàtica', 'P', 150, [], None, None),
    'informatica_GIN3-E': ('Ingeniería Informática', 'Enginyeria Informàtica', 'E', 15, [], None, None),
    'informatica_GIN3-M': ('Ingeniería Informática', 'Enginyeria Informàtica', 'M', 15, [], None, None),
    'telematica_GTT2-P': ('Ingeniería Telemática', 'Enginyeria Telemàtica', 'P', 45, [], None, None),
    'matematiques_GMA3-P': ('Matemáticas', 'Matemàtiques', 'P', 35, ['matematiques_GMA2-P'], None, None),
    # Facultat d'Economia i Empresa
    'economia-turisme_GET2-P': ('Doble grado en Economía y Turismo', 'Economia i Turisme', 'P', 30, [], None, None),
    'ade_GADE-P': ('Administración de Empresas', "Administració d'Empreses", 'P', 280, [], None, None),
    'ade_GADE-E': ('Administración de Empresas', "Administració d'Empreses", 'E', 30, [], None, None),
    'ade_GADE-M': ('Administración de Empresas', "Administració d'Empreses", 'M', 30, [], None, None),
    'economia_GECO-P': ('Economía', 'Economia', 'P', 90, [], None, None),
    # Facultat d'Educació
    'infantil-primaria_GEIP-P': ('Doble grado en Educación Infantil y Educación Primaria', 'Educació Infantil i Educació Primària', 'P', 30, ['primaria_GEIP-P'], None, EDU),
    'infantil-primaria_GEIP-E': ('Doble grado en Educación Infantil y Educación Primaria', 'Educació Infantil i Educació Primària', 'E', 20, ['primaria_GEIP-E'], None, EDU),
    'infantil-primaria_GEIP-M': ('Doble grado en Educación Infantil y Educación Primaria', 'Educació Infantil i Educació Primària', 'M', 20, ['primaria_GEIP-M'], None, EDU),
    'infantil_GEI2-P': ('Educación Infantil', 'Educació Infantil', 'P', 100, [], None, EDU),
    'primaria_GEP2-P': ('Educación Primaria', 'Educació Primària', 'P', 150, [], None, EDU),
    'edsocial_GEDS-P': ('Educación Social', 'Educació Social', 'P', 65, [], None, None),
    'edsocial_GEDS-V': ('Educación Social (en línea)', 'Educació Social', 'V', 55, [], 'Online (ez presentziala).|En línea (no presencial).', None),
    'activitatfisicaesport_GCAF-P': ('Ciencias de la Actividad Física y del Deporte', "Ciències de l'Activitat Física i de l'Esport", 'P', 35, [], None, None),
    'pedagogia_GPD3-P': ('Pedagogía', 'Pedagogia', 'P', 60, ['pedagogia_GPD2-P'], None, None),
    # Facultat d'Infermeria i Fisioteràpia
    'infermeria_GIF3-P': ('Enfermería', 'Infermeria', 'P', 155, [], None, None),
    'infermeria_GIF3-E': ('Enfermería', 'Infermeria', 'E', 25, [], None, None),
    'infermeria_GIF3-M': ('Enfermería', 'Infermeria', 'M', 20, [], None, None),
    'fisioterapia_GFT2-P': ('Fisioterapia', 'Fisioteràpia', 'P', 60, [], None, None),
    # Facultat de Ciències
    'matematiques-fisica_GMIF-P': ('Doble grado en Matemáticas y Física', 'Matemàtiques i Física', 'P', 10, [], None, None),
    'biologia_GBIO-P': ('Biología', 'Biologia', 'P', 90, [], None, None),
    'bioquimica_GBIQ-P': ('Bioquímica', 'Bioquímica', 'P', 60, [], None, None),
    'mar_GMAR-P': ('Ciencias del Mar', 'Ciències de la Mar', 'P', 35, [], None, None),
    'farmacia_GFAR-P': ('Farmacia', 'Farmàcia', 'P', 35, [], None, None),
    'fisica_GFIS-P': ('Física', 'Física', 'P', 50, [], None, None),
    'quimica_GQUI-P': ('Química', 'Química', 'P', 54, [], None, None),
    # Facultat de Dret
    'ade-dret_GAD3-P': ('Doble grado en Administración de Empresas y Derecho', "Dret i Administració d'Empreses", 'P', 40, ['ade-dret_GAD2-P'], None, None),
    'dret_GDRE-P': ('Derecho', 'Dret', 'P', 200, [], None, None),
    'dret_GDRE-E': ('Derecho', 'Dret', 'E', 30, [], None, None),
    'dret_GDRE-M': ('Derecho', 'Dret', 'M', 30, [], None, None),
    'rlaborals_GRL2-P': ('Relaciones Laborales', 'Relacions Laborals', 'P', 50, [], None, None),
    # Facultat de Filosofia i Lletres
    'anglesos_GEAN-P': ('Estudios Ingleses', 'Estudis Anglesos', 'P', 60, [], None, None),
    'historia_GHIS-P': ('Historia', 'Història', 'P', 70, [], None, None),
    'art_GHA2-P': ('Historia del Arte', "Història de l'Art", 'P', 70, [], None, None),
    'filosofia_GFIL-P': ('Filosofía', 'Filosofia', 'P', 40, [], None, None),
    'geografia_GGE3-P': ('Geografía', 'Geografia', 'P', 50, ['geografia_GGE2-P'], None, None),
    'catalanes_GLLC-P': ('Lengua y Literatura Catalanas', 'Llengua i Literatura Catalanes', 'P', 40, [], None, None),
    'espanyoles_GLLE-P': ('Lengua y Literatura Españolas', 'Llengua i Literatura Espanyoles', 'P', 40, [], None, None),
    'treballsocial_GTSO-P': ('Trabajo Social', 'Treball Social', 'P', 70, [], None, None),
    # Facultat de Medicina, Psicologia, Turisme
    'medicina_GMED-P': ('Medicina', 'Medicina', 'P', 69, [], None, None),
    'psicologia_GPS3-P': ('Psicología', 'Psicologia', 'P', 110, ['psicologia_GPS2-P'], None, None),
    'ade-turisme_GATU-P': ('Doble grado en Administración de Empresas y Turismo', "Administració d'Empreses i Turisme", 'P', 50, [], None, None),
    'turisme_GTUR-P': ('Turismo', 'Turisme', 'P', 140, [], None, None),
    'turisme_GTUR-M': ('Turismo', 'Turisme', 'M', 30, [], None, None),
    # Centres adscrits
    'odontologia_GODO-P': ('Odontología', 'Odontologia (ADEMA)', 'P', 40, [], ADEMA,
                           'ADEMAren onarpen-proba gainditu behar da (2025etik).|Hay que superar la prueba de admisión de ADEMA (desde 2025).'),
    'odontologia_GODO-A': ('Odontología (en inglés)', 'Odontologia (ADEMA)', 'P', 40, [], ADEMA + '|' + ENG, None),
    'bellesarts_GBAR-P': ('Bellas Artes', 'Belles Arts (ADEMA)', 'P', 36, [], ADEMA, None),
    'bellesarts_GBAR-A': ('Bellas Artes (en inglés)', 'Belles Arts (ADEMA)', 'P', 36, [], ADEMA + '|' + ENG, None),
    'nutricio_GNHD-P': ('Nutrición Humana y Dietética', 'Nutrició Humana i Dietètica (ADEMA)', 'P', 36, [], ADEMA, None),
    'direccio-hotelera_GDH2-P': ('Dirección Hotelera', "Direcció Hotelera (Escola Universitària d'Hoteleria)", 'P', 80, ['direccio-hotelera_GDHO-P'],
                                 "Zentro atxikia: Escola Universitària d'Hoteleria de les Illes Balears.|Centro adscrito: Escola Universitària d'Hoteleria de les Illes Balears.", None),
    'turisme_GTEF-E': ('Turismo', 'Turisme', 'E', 60, [],
                       "Zentro atxikia: Escola Universitària de Turisme del Consell Insular d'Eivissa i Formentera.|"
                       "Centro adscrito: Escola Universitària de Turisme del Consell Insular d'Eivissa i Formentera.", None),
}
CAMPUS = {'P': ('Palma', 'Palma'), 'E': ('Eivissa', 'Ibiza'), 'M': ('Menorca', 'Menorca'), 'V': ('Online', 'En línea')}


def num(s):
    return round(float(s.replace(',', '.')), 3)


def val(c, g):
    """(nota, taldea) → {c, f}"""
    c = num(c)
    if g in ('A', 'A1') and c > 5:
        return c, ''
    if g in ('B', 'B1') and c > 5:
        return c, 'E'
    if g == 'C' and c > 5:
        return c, 'P'
    assert c <= 5 or g == 'E', (c, g)
    return None, '*'


def wayback(f):
    s = open(os.path.join(HERE, 'html', f), encoding='latin-1').read()
    out = {}
    for m in re.finditer(r'<tr[^>]*>(.*?)</tr>', s[s.find('PAU i Cicles'):], flags=re.S):
        link = re.findall(r'href="[^"]*/grau/([^"/]+)/([^"/]+)/notesTallPla', m.group(1))
        if not link:
            continue
        code = link[0][0] + '_' + link[0][1]
        if code in out:  # hurrengo kupoa
            break
        cells = [' '.join(html.unescape(re.sub('<[^>]+>', ' ', c)).split()) for c in re.findall(r'<td[^>]*>(.*?)</td>', m.group(1), flags=re.S)]
        out[code] = (cells[1], cells[2].split(' ')[0].rstrip('*') if cells[2] else '', cells[4])
    return out


def last_jun(rows):
    jun = [r for r in rows if r[3].endswith('(JUN)')]
    return max(jun, key=lambda r: tuple(map(int, reversed(r[4].split('/'))))) if jun else None


def main():
    P = json.load(open(os.path.join(HERE, 'prozesuak.json')))
    W = json.load(open(os.path.join(HERE, 'haztapenak.json')))
    fpR = json.load(open(os.path.join(HERE, 'lh_adarrak.json')))
    wb23, wb22 = wayback('wayback_2023-12-09.html'), wayback('wayback_2023-06-02.html')
    assert set(P) == set(G), (set(P) ^ set(G))
    # 2023-12ko kopiako "Nota final 2022-23" = 2023-06ko "Nota de tall" (egiaztapena)
    for k, v in wb22.items():
        if k in wb23 and wb23[k][2]:
            assert num(v[0]) == num(wb23[k][2]), k
    weights, degrees, used = {}, [], set()
    for code, (cas, wk, camp, places, old, note, req) in G.items():
        w = dict(W[wk])
        rama = w.pop('rama')
        key = re.sub(r'[^A-Z0-9]+', '_', wk.upper().replace('À', 'A').replace('È', 'E').replace('É', 'E').replace('Í', 'I')
                     .replace('Ò', 'O').replace('Ó', 'O').replace('Ú', 'U').replace('Ç', 'C').replace("'", '')).strip('_')
        weights[key] = w
        used.add(wk)
        h = {}
        for y in YEARS:
            if y in P[code]['urteak']:
                r = last_jun(P[code]['urteak'][y])
                if r is None:
                    continue
                c, f = val(r[0], r[1].rstrip('*'))
            else:
                wb = wb23 if y == '2023' else wb22 if y == '2022' else {}
                hit = next((wb[k] for k in [code] + old if k in wb), None)
                if hit is None or not hit[0]:  # 2022: Pedagogiaren errenkada hutsik dago kopian
                    continue
                c, f = val(hit[0], hit[1])
            h[y] = {'p': places if y == '2026' else None, 'c': c, 'f': f}
        assert '2026' in h, code
        ce, cc = CAMPUS[camp]
        d = {'key': code.split('_')[1].lower().replace('-', '_'), 'campus': {'eus': ce, 'cas': cc}, 'eus': cas, 'cas': cas,
             'w': [key], 'rama': [rama], 'h': h}
        notes = [n for n in (note or '').split('|') if n]
        if notes:
            d['note'] = {'eus': ' '.join(notes[0::2]), 'cas': ' '.join(notes[1::2])}
        if req:
            e, c_ = req.split('|')
            d['req'] = {'eus': e, 'cas': c_}
        degrees.append(d)
        print(f"{code:34} {cas[:42]:42} {ce:8} {rama} " + ' '.join(f"{y}:{v['c'] if v['c'] else '-'}{v['f']}" for y, v in h.items()))
    assert used == set(W), set(W) - used
    pack = {
        'uni': {
            'code': 'uib', 'short': 'UIB',
            'name': {'eus': 'Balear Uharteetako Unibertsitatea', 'cas': 'Universitat de les Illes Balears'},
            'comm': {'eus': 'Balear Uharteak', 'cas': 'Illes Balears'},
            'max': 6,
            'src': {'cuts': 'https://estudis.uib.cat/estudis-de-grau/com-hi-pots-accedir/admissio/notes-de-tall',
                    'weights': 'https://estudis.uib.cat/estudis-de-grau/com-hi-pots-accedir/acces/parametres',
                    'prein': 'https://estudis.uib.cat/estudis-de-grau/com-hi-pots-accedir/admissio/convocatories/convocatoria-ordinaria'},
            'fpPrio': True,
            'fpSrc': 'https://estudis.uib.cat/estudis-de-grau/com-hi-pots-accedir/acces/tecnic/informacio-general_no',
            'fpR': fpR,
            'checked': '2026-12-03',
        },
        'weights': weights,
        'degrees': degrees,
    }
    json.dump(pack, open(os.path.join(HERE, 'pack.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(degrees), 'gradu,', len(weights), 'haztapen-errenkada')


if __name__ == '__main__':
    main()
