#!/usr/bin/env python3
"""Illes Balears (UIB): LHko zikloen adarrak, EHUren taularekiko aldeak → lh_adarrak.json {zikloaren kodea: [adarrak]}.

Erabilera: python3 lh_adarrak.py   (pdftotext behar da)

Iturria: "Vinculació dels títols de tècnic superior o equivalent a branques de coneixement a efectes d'admissió a Grau a
la UIB" (pdf/branques_cfgs.pdf, 2 orri, 126 titulu; estudis.uib.cat → Accés amb el títol de tècnic superior).
Titulu bakoitza errenkada bat da eta adarrak ● ikurrak (zutabea x posiziotik, `pdftotext -bbox`).
Izenak katalanez daude: EHUren zerrendako (iturriak/fp/zikloak.json) izen gaztelaniazkoarekin parekatzen dira (izen
normalizatuen antzekotasuna; izen bera LOGSE eta LOE planetan badago, biak). Antzekotasun baxuko kasuak `ALIAS`-en,
eskuz egiaztatuak.
EHUren zerrendako ziklo batzuk ez daude UIBren taulan (LOE titulu berriagoak, LOGSE batzuk, arte plastikoak): EHUren
adar berberekin geratzen dira (RD 1618/2011ren eranskina, bi tauletan berdina).
Kirol-teknikariak (pdf/branques_esport.pdf): 18 tituluak Osasun Zientziak + Gizarte eta Lege Zientziak = EHUren berdina
(eskuz egiaztatua; PDF horrek ez du bbox irakurketa onartzen).
1 Arte eta Humanitateak, 2 Zientziak, 3 Osasun Zientziak, 4 Gizarte eta Lege Zientziak, 5 Ingeniaritza eta Arkitektura.
Egiaztatua 2026-12-03.
"""
import difflib, html, json, os, re, subprocess, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = {1: 'Humanitats', 3: 'Salut', 4: 'Jurídiques', 5: 'Arquitectura'}  # 2 (Ciències) bere kabuz
# antzekotasun baxuko izenak (katalana → EHUren gaztelaniazko izen normalizatua)
ALIAS = {
    'adobs': 'curtidos',
    'so': 'sonido',
    'optica i ulleres': 'optica de anteojeria',
    'desenvolupament de productes de fusteria i moble': 'desarrollo de productos en carpinteria y mueble',
}


def plain(s):
    s = unicodedata.normalize('NFD', html.unescape(s).lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', s).split())


def read(pdf):
    out = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True, check=True).stdout
    rows = {}
    for pg in out.split('<page ')[1:]:
        W = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
             re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)]
        hdr = {}
        for k, lab in HEAD.items():  # goiburuko hitza (y txikiena: "Salut" titulu batean ere ager daiteke)
            w = min([w for w in W if w[4] == lab], key=lambda w: w[1])
            hdr[k] = (w[0] + w[2]) / 2
        cs = [w for w in W if w[4] == 'Ciències' and hdr[1] < (w[0] + w[2]) / 2 < hdr[3] - 15]
        hdr[2] = (cs[0][0] + cs[0][2]) / 2
        hy = max(w[3] for w in W if w[4] in ('Humanitats', 'Arquitectura', 'Jurídiques'))
        lines = []
        for w in sorted((w for w in W if w[1] > hy), key=lambda w: (w[1] + w[3]) / 2):
            y = (w[1] + w[3]) / 2
            if lines and y - lines[-1][0] <= 2:
                lines[-1][1].append(w)
            else:
                lines.append([y, [w]])
        for _, ws in lines:
            name = ' '.join(w[4] for w in sorted(ws) if w[4] != '●')
            r = set()
            for w in ws:
                if w[4] == '●':
                    k = min(hdr, key=lambda k: abs(hdr[k] - (w[0] + w[2]) / 2))
                    assert abs(hdr[k] - (w[0] + w[2]) / 2) < 8, (name, w)
                    r.add(k)
            if name:
                assert r and name not in rows, name
                rows[name] = sorted(r)
    return rows


def main():
    rows = read(os.path.join(HERE, 'pdf', 'branques_cfgs.pdf'))
    assert len(rows) == 126, len(rows)
    Z = [z for z in json.load(open(os.path.join(HERE, '..', '..', 'fp', 'zikloak.json'))) if z['kind'] == 'fp']
    ES = {}
    for z in Z:
        ES.setdefault(plain(z['name']), []).append(z)
    fpR, low = {}, []
    for name, r in rows.items():
        n = plain(re.sub(r'^Tècnic Superior (en )?', '', name))
        m = ALIAS.get(n) or difflib.get_close_matches(n, ES, n=1, cutoff=0.7)
        m = m if isinstance(m, str) else (m[0] if m else None)
        assert m in ES, ('parekatu gabea', name)
        for z in ES[m]:
            if sorted(z['r']) != r:
                assert z['code'] not in fpR or fpR[z['code']] == r, z['code']
                fpR[z['code']] = r
                print(f"  {z['code']} {z['plan'] or '':5} {z['name'][:58]:58} EHU {z['r']} → UIB {r}")
    json.dump(dict(sorted(fpR.items())), open(os.path.join(HERE, 'lh_adarrak.json'), 'w'), indent=0)
    print(len(rows), 'titulu;', len(fpR), 'ziklo EHUrekiko desberdinak')
    # kirol-teknikariak: errenkada bakoitzean bi ●, Osasun eta Gizarte zutabeetan (EHUren [3, 4])
    t = subprocess.run(['pdftotext', '-layout', os.path.join(HERE, 'pdf', 'branques_esport.pdf'), '-'],
                       capture_output=True, text=True, check=True).stdout
    sp = [l for l in t.splitlines() if l.startswith('Tècnic Esportiu Superior en')]
    assert len(sp) == 18 and all(l.count('●') == 2 for l in sp), len(sp)


if __name__ == '__main__':
    main()
