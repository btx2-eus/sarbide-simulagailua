"""Kataluniako haztapen-taula (Ponderacions-2027_v2.pdf, CIC / Generalitat) irakurtzen du.
Erabilera: python3 haztapenak.py  → haztapenak_2027.json  ({kodea: {"name", "uni", "w": {subj_id: 0.1|0.2}}})

Matrizea: gradua (kodea) × 27 batxilergoko modalitateko ikasgai. Zutabeak orri guztietan leku berean;
balioak testu-geruzatik, x-erdigunearen arabera (goiburuko testu bertikaletik neurtuta).
Literatura Castellana eta Literatura Catalana: Kataluniako modalitateko ikasgaiak, Euskadin ez daude → ez dira gordetzen.
"""
import re, json, os
from irakurri import rows, text, HERE

COLS = [(355, 'musika_analisia'), (371.5, 'arte_eszenikoak'), (388, 'biologia'), (404, 'zientzia_orokorrak'),
        (420.5, 'korua'), (437, 'marrazketa_artistikoa'), (453, 'marrazketa_teknikoa'), (472, 'marrazketa_teknikoa_ap'),
        (490, 'diseinua'), (507, 'fisika'), (523, 'oinarri_artistikoak'), (542, 'enpresa'), (561, 'geografia'),
        (577, 'geologia'), (594, 'musika_historia'), (610, 'artearen_historia'), (626, None), (643, None),
        (659, 'literatura_dramatikoa'), (675, 'greziera'), (692, 'latina'), (708, 'matematika'), (724, 'mate_gz'),
        (740.5, 'mugimenduak'), (757, 'kimika'), (773, 'teknika_grafikoak'), (791, 'teknologia')]
VAL = re.compile(r"0[,.'][12]")


def main():
    out, conflicts = {}, {}
    for code, ws in rows('Ponderacions-2027_v2.pdf', 60, ymax_gap=9):
        w = {}
        for x in ws:
            if x[0] < 345:
                continue
            if not VAL.fullmatch(x[4]):
                continue
            xc = (x[0] + x[2]) / 2
            cx, sid = min(COLS, key=lambda c: abs(c[0] - xc))
            assert abs(cx - xc) < 5, (code, x)
            if sid:
                w[sid] = max(w.get(sid, 0), float(x[4][0] + '.' + x[4][2]))
        d = {'name': text(ws, 60, 290), 'uni': text(ws, 290, 345), 'w': w}
        if code in out:
            # gradu bikoitzak bi ordenatan agertzen dira ("A / B" eta "B / A"); desberdinak badira, altuena
            a = out[code]['w']
            if a != w:
                conflicts[code] = {k: [a.get(k), w.get(k)] for k in set(a) | set(w) if a.get(k) != w.get(k)}
                d['w'] = {k: max(a.get(k, 0), w.get(k, 0)) for k in set(a) | set(w)}
            d['name'] = out[code]['name']
        out[code] = d
    json.dump({'weights': out, 'conflicts': conflicts}, open(os.path.join(HERE, 'haztapenak_2027.json'), 'w'),
              ensure_ascii=False, indent=0)
    print('haztapenak_2027.json', len(out), 'gatazkak:', conflicts)


if __name__ == '__main__':
    main()
