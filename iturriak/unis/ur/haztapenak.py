"""Errioxako Unibertsitatearen haztapen-taula irakurtzen du (pdftotext -bbox).

Erabilera: python3 haztapenak.py Parametros_ponderacion_2026_27.pdf > haztapenak.json

Orri bakoitzean taula bat: errenkadak = graduak, zutabeak = ikasgaiak (COLS, PDFko ordenan).
Zutabeen x-zentroak "Educación Infantil" errenkadatik hartzen dira (zutabe guztiak beteta ditu),
eta beste balio bakoitza x-zentro hurbilenari esleitzen zaio.
Atzerriko hizkuntzak (ingelesa, frantsesa, alemana) → `atzerri1`; scriptak egiaztatzen du hiru balioak berdinak direla.
"""
import html, json, re, subprocess, sys

COLS = {
    1: ['gaztelania', 'atzerri1', 'espainiako_historia', 'filosofiaren_historia', 'matematika', 'mate_gz', 'latina',
        'musika_analisia', 'arte_eszenikoak', 'marrazketa_artistikoa', 'zientzia_orokorrak'],
    2: ['biologia', 'fisika', 'kimika', 'marrazketa_teknikoa', 'diseinua', 'artearen_historia', 'geografia', 'greziera',
        'oinarri_artistikoak', 'enpresa', 'geologia', 'teknologia', 'marrazketa_teknikoa_ap', 'teknika_grafikoak'],
    3: ['korua', 'musika_historia', 'literatura_dramatikoa', 'mugimenduak', 'atzerri1', 'atzerri1'],
}
VAL = re.compile(r'^0[.,][12]$')


def words(pdf):
    out = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True, check=True).stdout
    page, res = 0, []
    for line in out.splitlines():
        if '<page ' in line:
            page += 1
        m = re.search(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*)</word>', line)
        if m:
            x0, y0, x1, y1 = map(float, m.groups()[:4])
            res.append((page, (x0 + x1) / 2, (y0 + y1) / 2, x0, html.unescape(m.group(5))))
    return res


def main(pdf):
    W = {}
    ws = words(pdf)
    for page, cols in COLS.items():
        pw = [w for w in ws if w[0] == page]
        vals = [w for w in pw if VAL.match(w[4])]
        # graduen errenkadak: balioen y-ak multzokatuta; izena = ezkerreko hitzak (x < lehen balioa) y berean
        ys = sorted({round(v[2]) for v in vals})
        rows = []
        for y in ys:
            if rows and y - rows[-1] <= 2:
                continue
            rows.append(y)
        first_x = min(v[3] for v in vals)
        table = {}
        for y in rows:
            name = ' '.join(w[4] for w in sorted(pw, key=lambda w: w[3]) if abs(w[2] - y) <= 3 and w[3] < first_x - 5)
            # balioak dituzten errenkadak bakarrik; hutsik daudenak ez dira hemen agertzen
            table[name] = sorted((v[1], float(v[4].replace(',', '.'))) for v in vals if abs(v[2] - y) <= 3)
        ref = [x for x, _ in table['Educación Infantil']]
        assert len(ref) == len(cols), (page, len(ref), len(cols))
        for name, cells in table.items():
            row = W.setdefault(name, {})
            for x, v in cells:
                i = min(range(len(ref)), key=lambda k: abs(ref[k] - x))
                assert abs(ref[i] - x) < 12, (page, name, x)
                sid = cols[i]
                if sid in row and row[sid] != v:
                    raise SystemExit(f'{name}: {sid} bi balio ({row[sid]} / {v})')
                row[sid] = v
    # hizkuntza bat haztatzen bada, hirurak haztatzen dira (egiaztatuta goian: balio desberdinik ez)
    json.dump(W, sys.stdout, ensure_ascii=False, indent=1, sort_keys=True)
    print()


if __name__ == '__main__':
    main(sys.argv[1])
