"""Madrilgo unibertsitate publikoen haztapen-taula (ponderaciones-27-28_10-11-26.pdf) irakurtzen du.
Erabilera: python3 haztapenak.py PDF > haztapenak_2027_2028.json   ({"Gradua (UNI)": {subj_id: 0.1|0.2}})
Zutabeak (27) beti leku berean daude; balioak testu-geruzatik, x-posizioaren arabera.
"""
import re, sys, json, html, subprocess

# zutabearen x-erdigunea (pt) → ikasgaiaren id-a (build_data.py SUBJ)
COLS = [(302, 'musika_analisia'), (324, 'arte_eszenikoak'), (346, 'zientzia_orokorrak'), (366, 'marrazketa_artistikoa'),
        (384.5, 'latina'), (404, 'matematika'), (424.5, 'mate_gz'), (445, 'biologia'), (465, 'korua'),
        (486, 'marrazketa_teknikoa'), (508, 'marrazketa_teknikoa_ap'), (528.5, 'diseinua'), (548.5, 'enpresa'),
        (569, 'fisika'), (589.5, 'oinarri_artistikoak'), (608.5, 'geografia'), (626, 'geologia'), (644, 'greziera'),
        (662, 'HIST'), (681, 'musika_historia'), (698.5, 'artearen_historia'), (717, 'literatura_dramatikoa'),
        (735, 'mugimenduak'), (754, 'kimika'), (772.5, 'teknika_grafikoak'), (791.5, 'teknologia'), (811, 'atzerri2')]


def main(pdf):
    xml = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    out, notes, conflicts = {}, {}, {}
    for page in re.findall(r'<page.*?</page>', xml, re.S):
        ws = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
              re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page)]
        vals = [w for w in ws if re.fullmatch(r'0[,.][12](\(\d\))?', w[4]) or re.fullmatch(r'0[,.][12]', w[4])]
        # one table row per y-cluster of values; the degree name may wrap over 2-3 lines around it
        vys = []
        for v in sorted(vals, key=lambda v: (v[1] + v[3]) / 2):
            yc = (v[1] + v[3]) / 2
            if vys and abs(vys[-1] - yc) < 2.5:
                continue
            vys.append(yc)
        nameword = [w for w in ws if w[2] < 290 and w[1] > 195 and w[0] > 30 and w[4] != 'GRADOS']
        groups = {y: [] for y in vys}
        for w in nameword:
            wy = (w[1] + w[3]) / 2
            y = min(vys, key=lambda y: abs(y - wy)) if vys else None
            if y is not None and abs(y - wy) < 12:
                groups[y].append(w)
        for y in vys:
            nw = groups[y]
            name = ' '.join(w[4] for w in sorted(nw, key=lambda w: (round((w[1] + w[3]) / 2), w[0])))
            marks = re.findall(r'\((\d)\)', name)
            name = re.sub(r'\s*\(\d\)\s*', ' ', name).strip()
            if not re.search(r'\b(UAH|UAM|UC3M|UCM|UPM|URJC)\b', name):
                print('ez da izena:', y, name, file=sys.stderr)
                continue
            row = {}
            for v in vals:
                if abs((v[1] + v[3]) / 2 - y) < 4:
                    xc = (v[0] + v[2]) / 2
                    x, sid = min(COLS, key=lambda c: abs(c[0] - xc))
                    assert abs(x - xc) < 8, (name, v)
                    coef = float(v[4][:3].replace(',', '.'))
                    if sid == 'HIST':
                        for h in ('filosofiaren_historia', 'espainiako_historia'):
                            row[h + '@adm'] = coef
                    else:
                        row[sid] = coef
            # footnotes: (1) only Historia de la Filosofía weights; (2) only French as the additional language
            marks += [m for w in ws if abs((w[1] + w[3]) / 2 - y) < 4 and w[0] > 290 for m in re.findall(r'\((\d)\)', w[4])]
            if '1' in marks:
                row.pop('espainiako_historia@adm', None)
            if marks:
                notes[name] = sorted(set(marks))
            if name in out and out[name] != row:
                # double degrees appear under both branches; where the two rows disagree keep the higher
                # coefficient and record the conflict
                a = out[name]
                diff = {k: [a.get(k), row.get(k)] for k in set(a) | set(row) if a.get(k) != row.get(k)}
                conflicts[name] = diff
                row = {k: max(a.get(k, 0), row.get(k, 0)) for k in set(a) | set(row)}
            out[name] = row
    json.dump({'weights': out, 'footnotes': notes, 'conflicts': conflicts}, sys.stdout, ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main(sys.argv[1])
