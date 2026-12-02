"""Zaragozako Unibertsitateko haztapen-taula (anexo1ponder2627.pdf, 2026-2027 eta hurrengoak) irakurtzen du.
Erabilera: python3 haztapenak.py  → haztapenak_2627.json {"izena": {"rama": "C", "campus": ["Z"], "w": {ikasgaia: 0.2}}}

Orri bakarra; zutabeen goiburuak biratuta daude, x-erdiguneak goiburutik hartuta (COLS).
Atzerriko hizkuntza (ingelesa, frantsesa, alemana) → `atzerri1`; scriptak egiaztatzen du hiru balioak berdinak direla.
"""
import re, json, html, subprocess, os

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = 'anexo1ponder2627.pdf'
COLS = [(171, 'gaztelania'), (185, 'espainiako_historia'), (198, 'filosofiaren_historia'), (211, 'ing'), (224, 'fra'),
        (237, 'ale'), (251, 'matematika'), (264, 'mate_gz'), (277, 'biologia'), (290, 'geologia'), (304, 'fisika'),
        (317, 'kimika'), (330, 'marrazketa_teknikoa'), (343, 'teknologia'), (356, 'enpresa'), (370, 'latina'),
        (383, 'greziera'), (396, 'geografia'), (409, 'artearen_historia'), (423, 'musika_analisia'),
        (436, 'arte_eszenikoak'), (449, 'korua'), (462, 'musika_historia'), (475, 'literatura_dramatikoa'),
        (489, 'marrazketa_artistikoa'), (502, 'marrazketa_teknikoa_ap'), (515, 'diseinua'), (528, 'oinarri_artistikoak'),
        (541, 'teknika_grafikoak'), (555, 'zientzia_orokorrak'), (568, 'mugimenduak')]
VAL = re.compile(r'0,[12]')


def words():
    xml = subprocess.run(['pdftotext', '-bbox', os.path.join(HERE, PDF), '-'], capture_output=True, text=True).stdout
    return [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
            re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', xml)]


def main():
    ws = [w for w in words() if 149.5 < w[1] < 790]
    ramas = [w for w in ws if 152 <= w[0] and w[2] <= 163 and w[4] in ('C', 'CS', 'SJ', 'AH', 'IA')]
    out = {}
    for r in sorted(ramas, key=lambda w: w[1]):
        yc = (r[1] + r[3]) / 2
        row = [w for w in ws if abs((w[1] + w[3]) / 2 - yc) < 3.2 and w is not r]
        # izena: ezkerreko zutabea; bi lerrotan badago, goiko/beheko lerroak ere bai
        name_ws = [w for w in ws if w[2] < 150 and abs((w[1] + w[3]) / 2 - yc) < 7]
        name_ws.sort(key=lambda w: (round(w[1]), w[0]))
        name = ' '.join(w[4] for w in name_ws)
        w = {}
        for x in row:
            if x[0] < 163 or not VAL.fullmatch(x[4]):
                continue
            xc = (x[0] + x[2]) / 2
            cx, sid = min(COLS, key=lambda c: abs(c[0] - xc))
            assert abs(cx - xc) < 4, (name, x)
            assert sid not in w, (name, sid)
            w[sid] = float(x[4].replace(',', '.'))
        fl = {k: w.pop(k) for k in ('ing', 'fra', 'ale') if k in w}
        if fl:
            assert len(fl) == 3 and len(set(fl.values())) == 1, (name, fl)
            w['atzerri1'] = fl['ing']
        m = re.search(r'\(([HLATZ ,.]+)\)\s*$', name)
        campus = [c.strip() for c in m.group(1).split(',')] if m else []
        out[name] = {'rama': r[4], 'campus': campus, 'w': dict(sorted(w.items()))}
    json.dump(out, open(os.path.join(HERE, 'haztapenak_2627.json'), 'w'), ensure_ascii=False, indent=0)
    print('haztapenak_2627.json', len(out))
    for k, v in out.items():
        print(f"{v['rama']:4} {','.join(v['campus']):9} {k[:70]:70} {v['w']}")


if __name__ == '__main__':
    main()
