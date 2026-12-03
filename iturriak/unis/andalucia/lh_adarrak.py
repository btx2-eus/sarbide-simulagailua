#!/usr/bin/env python3
"""Andaluzia (DUA): LHko lehentasuna → lh_adarrak.json {"fpR": {...}, "grados": {izena: {rama, fpAll?, fpC?}}}.

Erabilera: python3 lotura.py (sarea) && python3 lh_adarrak.py

Sarrera: lotura.json (DUAren gradu ↔ ziklo lotura osoa) eta csv/nc_2026.csv (graduen ÁREA zutabea: AYH, C, IYA, SD, SYJ
edo SIN).
1. Zikloaren adarrak: adar bakarreko graduetatik (ÁREA ≠ SIN): zikloa adar horretako graduen erdiak baino gehiagotan
   badago, adar horri lotuta dago (datuetan beti % 100 edo ~% 5 da, beraz araua garbia da).
   EHUren taularekiko (iturriak/fp/zikloak.json) aldeak → `fpR`. EHUren zerrendako zikloak DUAren zerrendan ez badaude
   (adib. LOEko aeronautikako bost tituluak), `[]`: inongo gradutan ez dute lehentasunik.
2. Gradu bakoitzaren salbuespenak (adarretik ez datozen zikloak, adib. Psikologia ← Integración Social, Mediación
   Comunicativa; Veterinaria ← Ganadería) → `fpC`.
3. ÁREA = SIN (bi adarretako gradu bikoitzak): DUAren kontsultak bi adarrei lotutako zikloak bakarrik ematen ditu
   (c_area_cjta_1 ETA c_area_cjta_2) → `rama` = bi adarrak eta `fpAll: true`; adar-bikotea datuetatik ateratzen da
   (bikote bakarrak ematen du zerrenda zehatza, salbuespenak `fpC`-n).
Egiaztapena: eredua (fpR + fpC + fpAll) DUAren zerrendaren berdina da gradu guztietan (script-ak egiaztatzen du).
1 Arte eta Humanitateak, 2 Zientziak, 3 Osasun Zientziak, 4 Gizarte eta Lege Zientziak, 5 Ingeniaritza eta Arkitektura.
"""
import csv, io, itertools, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
NUM = {'AYH': 1, 'C': 2, 'SD': 3, 'SYJ': 4, 'IYA': 5}
# DUAren izena → EHUren zerrendako kodea, izen normalizatuak bat ez datozenean
ALIAS = {
    'ANIMACIONES 3D, JUEGOS Y ENTORNOS INTERACTIVOS': '735',
    'DESARROLLO DE PROYECTOS DE INSTAL.DE FLUÍDOS,TÉRMICAS Y DE MANUTENCIÓN': '544',
    'DOCUMENTACIÓN Y ADMINISTRACIÓN SANITARIA': '778',
    'ESMALTES ARTISTICOS AL FUEGO SOBRE METALES': '629',
    'ESTILISMO DE TEJIDOS DE CALADA': '637',
    'FABRICACIÓN  Y TRANFORMACIÓN DE PRODUCTOS DE VIDRIO': '573',
    'INFORMACIÓN Y COMERCIALIZACIÓN TURÍSTICAS': '532',
    'MANTENIMIENTO DE INSTALACIONES TÉRMICAS Y DE FLUIDOS': '722',
    'ORGANIZACIÓN Y MANTENIMIENTO DE MAQUINARIAS DE BUQUES Y EMBARCACIONES': '767',
    'ORTOPRÓTESIS Y PRODUCTO DE APOYO': '772',
    'PIRAGÜISMO AGUAS BRAVAS': '916',
    'PIRAGÜISMO AGUAS TRANQUILAS': '917',
    'PRODUCCIÓN EN INDUSTRIAS DE ARTES GRÁFICAS': '510',
    'REALIZACIÓN DE PROYECTOS DE AUDIOVISUALES Y ESPECTÁCULOS': '761',
    'TEJIDOS DE BAJO LIZO': '638',
}
# DUAren zikloak EHUren zerrendan ez daudenak (ezin dira aplikazioan aukeratu): arte plastikoetako sei titulu
NOT_EHU = {'ARTES APLICADAS DE LA ESCULTURA', 'ARTES APLICADAS DE LA MADERA', 'ARTES APLICADAS DE LA PIEDRA',
           'ARTES APLICADAS DEL METAL', 'FOTOGRAFIA ARTISTICA', 'PAVIMENTOS Y REVESTIMIENTOS CERAMICOS'}


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', s).split())


def main():
    L = json.load(open(os.path.join(HERE, 'lotura.json')))
    G = {plain(g): {L['cycles'][i] for i in ix} for g, ix in L['grados'].items()}
    rows = list(csv.reader(io.StringIO(open(os.path.join(HERE, 'csv', 'nc_2026.csv'), encoding='latin-1').read()), delimiter=';'))[1:]
    area = {}
    for r in rows:
        area.setdefault(plain(r[3]), set()).add(r[5])
    Z = json.load(open(os.path.join(HERE, '..', '..', 'fp', 'zikloak.json')))
    byname = {}
    for z in Z:
        byname.setdefault(plain(z['name']), []).append(str(z['code']))
    # DUA zikloa → EHU kodeak
    code = {}
    for c in L['cycles']:
        if c in ALIAS:
            code[c] = [ALIAS[c]]
        elif plain(c) in byname:
            code[c] = byname[plain(c)]
        else:
            assert c in NOT_EHU, f'ziklo ezezaguna: {c}'
    # 1. zikloen adarrak, adar bakarreko graduetatik
    single = {g: next(iter(area[g])) for g in G if g in area and len(area[g]) == 1 and next(iter(area[g])) != 'SIN'}
    by = {a: [g for g, x in single.items() if x == a] for a in NUM}
    CR = {c: sorted(a for a in NUM if sum(c in G[g] for g in by[a]) * 2 > len(by[a])) for c in L['cycles']}
    for c in L['cycles']:
        for a in NUM:
            f = sum(c in G[g] for g in by[a]) / len(by[a])
            assert f == 1 or f < 0.1, (c, a, f)  # araua garbia
    fpR = {}
    Zr = {str(z['code']): sorted(z['r']) for z in Z}
    seen = set()
    for c, codes in code.items():
        r = sorted(NUM[a] for a in CR[c])
        for k in codes:
            seen.add(k)
            if r != Zr[k]:
                fpR[k] = r
    for k in Zr:
        if k not in seen:
            fpR[k] = []  # DUAren zerrendan ez dago: lehentasunik ez
    # 2-3. graduak
    out, bad = {}, []
    for g, S in sorted(G.items()):
        A = area.get(g)
        if not A:
            bad.append(f'CSVn ez: {g}')
            continue
        if A == {'SIN'}:
            best = None
            for p in itertools.combinations(NUM, 2):
                inter = {c for c in L['cycles'] if all(x in CR[c] for x in p)}
                if inter <= S and (best is None or len(S - inter) < len(best[1])):
                    best = (p, S - inter)
            assert best and len(best[1]) <= 2, (g, best)
            d = {'rama': sorted(NUM[a] for a in best[0]), 'fpAll': True}
            extra = best[1]
        elif len(A) == 1:
            a = next(iter(A))
            pred = {c for c in L['cycles'] if a in CR[c]}
            assert pred <= S, (g, sorted(pred - S))
            d = {'rama': [NUM[a]]}
            extra = S - pred
        else:  # izen bera bi adarretan (Óptica y Optometría: SD eta C): DUAren zerrenda bien batura da
            d = {}
            extra = set()
        fpC = sorted({k for c in extra for k in code.get(c, [])})
        if fpC:
            d['fpC'] = fpC
        out[g] = d
    if bad:
        print('\n'.join(bad), file=sys.stderr)
    json.dump({'fpR': dict(sorted(fpR.items())), 'grados': out}, open(os.path.join(HERE, 'lh_adarrak.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(len(fpR), 'ziklo EHUrekiko desberdinak;', sum('fpC' in d for d in out.values()), 'gradu fpC-rekin;',
          sum('fpAll' in d for d in out.values()), 'gradu fpAll-ekin', file=sys.stderr)
    for k, r in sorted(fpR.items()):
        z = next(z for z in Z if str(z['code']) == k)
        print(f'  {k} {z["name"][:60]:60} EHU {Zr[k]} → {r}', file=sys.stderr)
    for g, d in out.items():
        if 'fpC' in d:
            print('  fpC', g, d['fpC'], file=sys.stderr)


if __name__ == '__main__':
    main()
