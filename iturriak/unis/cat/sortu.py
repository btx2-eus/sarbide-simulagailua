"""Kataluniako pakete (pack.json) sortzen du irakurri.py eta haztapenak.py-ren JSONetatik.
Erabilera: python3 irakurri.py && python3 haztapenak.py && python3 sortu.py

- Graduak: "Preinscripció universitària 2026, convocatòria juny" zerrendako unibertsitate publikoen centre PROPIAK
  ("U. Pública"); zentro atxikiak ("U. Pública CA", matrikula pribatua) eta UVic-UCC (pribatua) kanpo.
- Ebaki-notak: PAU/CFGS bidea, ekaineko deialdia, PROZESUAREN AMAIERAKOA (azken esleipena), EHUren irizpide bera.
  2022-2025: "Notes de tall via PAU-CFGS 2021-2025" (inici / final zutabeak → final); 2026: 7. esleipena (14-10-2026).
- Urte zaharrak kodearen bidez lotzen dira; kodea aldatu bada, izena (osagaiak ordena axola gabe) + herria + unibertsitatea.
"""
import json, re, os, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = [2022, 2023, 2024, 2025, 2026]
EXCLUDE_OBS = {'24'}  # EBtik kanpoko ikasleentzat bakarrik
EXCLUDE = {'10120'}   # Investigació Privada: títol propi (ez ofiziala)
NAME_FIX = {
    '31111': "Enginyeria de Tecnologies i Serveis de Telecomunicació (esp. Telecomunicació, Audiovisuals i Telemàtica, "
             "inclou xarxes i internet), Grau en + Màster Universitari Enginyeria de Telecomunicació "
             "(PARS: Enginyer/a de Telecomunicació)",
    '31086': "Enginyeria de Tecnologies i Serveis de Telecomunicació (especialitats en Telecomunicació, Audiovisuals i "
             "Telemàtica, que inclou xarxes i internet)",
}


def J(fn):
    return json.load(open(os.path.join(HERE, fn)))


def ascii_(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def comps(name):
    n = ascii_(name)
    n = re.sub(r'\((agrupacio de simultaneitat|simultaneitat|agrupacio)\)', ' ', n)
    return frozenset(re.sub(r'[^a-z0-9]', '', c) for c in re.split(r' / |/', n) if c.strip())


def pobs(p):
    return frozenset(re.sub(r'[^a-z]', '', x) for x in ascii_(p).split(','))


def key(name, pob, uni):
    return (comps(name), pobs(pob), uni.split(' ')[0])


# jakintza-adarra izenaren osagaiaren arabera (RUCTeko ohiko sailkapena; Generalitatearen agiriek ez dute adarra ematen)
RAMA_RULES = [
    (5, r'^enginyeria|enginyeria de|arquitectura|paisatgisme|nautica|tecnologies marines|intel.ligencia artificial|'
        r'artificial intelligence|ciencia i enginyeria de dades|videojocs|disseny digital|ciutats intel|'
        r'tecnologies industrials|tecnologies i direccio d.empreses agroalimentaries|ciencies i tecnologies del mar|'
        r'tecnologies i serveis de telecomunicacio'),
    (3, r'medicina|infermeria|fisioterapia|farmacia|odontologia|podologia|logopedia|nutricio|optica|psicologia|'
        r'ciencies biomediques|veterinaria'),
    (2, r'^biologia|bioquimica|biotecnologia|bioinformatica|^ciencies$|ciencies ambientals|^fisica|geologia|'
        r'^matematiques|matematica computacional|^quimica|genetica|microbiologia|nanociencia|ciencies del mar|'
        r'ciencia i produccio animal|conservacio de la natura|estadistica|enologia|ciencia i tecnologia dels aliments|'
        r'innovacio i seguretat alimentaria|antropologia i evolucio humana'),
    (1, r'belles arts|arqueologia|antiguitat|conservacio|restauracio|^estudis (d.angles|de catala|anglesos|arabs|d.asia|'
        r'literaris)|filologia|^filosofia$|^historia$|historia de l.art|humanitats|linguistica|llengua|llengues|'
        r'musicologia|traduccio|^angles$|^frances$|^corea$|^disseny$|comunicacio cultural|ciencia, tecnologia i humanitats|'
        r'estudis socioculturals de genere|grau obert'),
]


def rama_of(name):
    n = ascii_(name)
    n = re.sub(r',? ?grau en \+ master.*|\+ master.*', '', n)
    n = re.sub(r'\((agrupacio de simultaneitat|simultaneitat|agrupacio)\)', ' ', n)
    out = set()
    for part in re.split(r' / | - |/', n):
        part = re.sub(r'\s*\([^)]*\)', '', part).strip(' -')
        if not part:
            continue
        r = next((r for r, rx in RAMA_RULES if re.search(rx, part)), 4)
        if part == 'grau obert, programa de':
            out |= {1, 4}
        out.add(r)
    return sorted(out)


def reqs(code, d):
    obs = d['obs'].split('-')
    out = []
    if '19' in obs or '29' in obs or '01' in obs:
        out.append(('Gaitasun pertsonaleko proba (PAP) gainditu behar da (Generalitatek antolatua; Hezkuntzako graduak).',
                    'Hay que superar la prueba de aptitud personal (PAP), organizada por la Generalitat (grados de Educación).'))
    if '26' in obs:
        out.append(('Ingelesa B2 (MCER) behar da; bestela, maila-proba.', 'Se requiere inglés B2 (MCER); si no, prueba de nivel.'))
    if not out:
        return None
    return {'eus': ' '.join(a for a, _ in out), 'cas': ' '.join(b for _, b in out)}


def note_of(code, d):
    obs = d['obs'].split('-')
    out = []
    if '06' in obs:
        out.append(('Otsailean hasten da.', 'Empieza en febrero.'))
    if '14' in obs:
        out.append(('Birtuala edo erdi-presentziala (URV / UOC).', 'Virtual o semipresencial (URV / UOC).'))
    if '11' in obs:
        out.append(('Lehen hiru ikasturteak Lleidan, beste hirurak Igualadan.', 'Los tres primeros cursos en Lleida y los tres siguientes en Igualada.'))
    if '28' in obs:
        out.append(('PARS: gradua + masterra jarraian.', 'PARS: grado + máster encadenados.'))
    if '07' in obs:
        out.append(('Lehen urtean ikasketak esploratu, bigarrenean UPFko gradua aukeratu.',
                    'El primer año se exploran estudios y en el segundo se elige el grado de la UPF.'))
    if not out:
        return None
    return {'eus': ' '.join(a for a, _ in out), 'cas': ' '.join(b for _, b in out)}


def main():
    pl, c5, c6, p25 = J('plazak_2026.json'), J('ebakiak_2021_2025.json'), J('ebakiak_2026.json'), J('plazak_2025.json')
    hw = J('haztapenak_2027.json')['weights']
    k5, kp25 = {}, {}
    for c, v in c5.items():
        k5.setdefault(key(v['name'], v['pob'], v['uni']), []).append(c)
    for c, v in p25.items():
        kp25.setdefault(key(v['name'], v['pob'], v['uni']), []).append(c)
    weights, wrow, degs, link, skipped = {}, {}, [], {}, []
    for code, d in pl.items():
        if d['tipus'] != 'U. Pública' or code in EXCLUDE or EXCLUDE_OBS & set(d['obs'].split('-')):
            continue
        name = NAME_FIX.get(code, d['name'])
        uni0 = d['uni'].split(' ')[0]
        kk = key(name, d['pob'], d['uni'])
        old = code if code in c5 and uni0 in ' '.join((c5[code]['uni'], c5[code]['pob'], c5[code]['name'])) else None
        if old is None and len(k5.get(kk, [])) == 1:
            old = k5[kk][0]
        link[code] = old
        h = {}
        for y in YEARS[:-1]:
            v = c5.get(old, {}).get(f'{y}f') if old else None
            if v is not None:
                h[str(y)] = {'p': None, 'c': v, 'f': ''}
        if '2025' in h:
            o25 = old if old in p25 else (kp25.get(kk, [None])[0] if len(kp25.get(kk, [])) == 1 else None)
            if o25:
                h['2025']['p'] = p25[o25]['p']
        cut = c6.get(code, {}).get('c')
        if cut is None:
            skipped.append((code, name, '2026ko ebaki-notarik ez'))
            continue
        h['2026'] = {'p': d['p'], 'c': cut, 'f': ''}
        if code not in hw:
            skipped.append((code, name, 'haztapenik ez'))
            continue
        wkey = json.dumps(hw[code]['w'], sort_keys=True)
        if wkey not in wrow:
            wrow[wkey] = 'R' + str(len(wrow) + 1)
            weights[wrow[wkey]] = dict(sorted(hw[code]['w'].items()))
        unis = d['uni']
        pob = d['pob'].replace(', ', ' / ')
        campus = {'eus': f'{unis} · {pob}', 'cas': f'{unis} · {pob}'}
        g = {'key': 'c' + code, 'campus': campus, 'eus': name, 'cas': name, 'w': [wrow[wkey]], 'rama': rama_of(name),
             'h': dict(sorted(h.items()))}
        r = reqs(code, d)
        if r:
            g['req'] = r
        n = note_of(code, d)
        if n:
            g['note'] = n
        degs.append(g)
    degs.sort(key=lambda g: (ascii_(g['cas']), g['campus']['cas']))
    pack = {
        'uni': {
            'code': 'cat',
            'short': {'eus': 'Katalunia', 'cas': 'Cataluña'},
            'pub': {'eus': 'Generalitateak', 'cas': 'la Generalitat de Catalunya'},
            'name': {'eus': 'Kataluniako unibertsitate publikoak (aurre-matrikula bakarra)',
                     'cas': 'Universidades públicas de Cataluña (preinscripción única)'},
            'comm': {'eus': 'Katalunia', 'cas': 'Cataluña'},
            'max': 8,
            'src': {'cuts': 'https://universitats.gencat.cat/ca/preinscripcions/notes-tall/',
                    'weights': 'https://universitats.gencat.cat/web/.content/02_preinscripcio/enllac-documents/Ponderacions-2027_v2.pdf',
                    'prein': 'https://universitats.gencat.cat/ca/preinscripcions/'},
            # LHko lehentasunik ez (lanbide-familia → adarra): onarpen-notaren arabera bakarrik (Generalitatea, ohiko galderak); egiaztatua 2026-12-02
            'fpPrio': False,
            'fpSrc': 'https://universitats.gencat.cat/ca/acces-universitat/preguntes-frequents-acces-universitat/',
            'checked': '2026-12-02',
        },
        'weights': weights,
        'degrees': degs,
    }
    json.dump(pack, open(os.path.join(HERE, 'pack.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump({c: o for c, o in link.items()}, open(os.path.join(HERE, 'lotura.json'), 'w'), indent=0)
    nh = sum(1 for g in degs if len(g['h']) == 1)
    print(f'{len(degs)} gradu, {len(weights)} haztapen-lerro; 2026 bakarrik: {nh}')
    for s in skipped:
        print('  kanpo:', *s)


if __name__ == '__main__':
    main()
