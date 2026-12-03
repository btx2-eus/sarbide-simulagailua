#!/usr/bin/env python3
"""Andaluzia (DUA): haztapen-taulak → haztapenak.json.

Erabilera: python3 haztapenak.py   (macOS: pdftoppm, pdftotext eta swiftc behar dira)

Iturriak:
  pdf/ponderaciones_2027-28_BOJA192-2025.pdf  BOJA 192, 2025-10-06: DUAren Batzordearen 2025-05-15eko Akordioa; 3.-12. orriak
      (BOJA 207, 2025-10-28: "a partir del curso 2026-2027" = 2026-27an deitutako onarpena, hau da, 2027-28ko sarrera).
  pdf/ponderaciones_complementarias_BOJA112-2026.pdf  BOJA 112, 2026-06-12: 2026-06-01eko Akordio osagarria (gradu berriak);
      4. orria = "procedimientos de admisión en el curso académico 2027-2028" (3. orria 2026-27koa da, ez da erabiltzen).

Arazoa: taulen letra-tipoak (SourceSansPro, CID) ez du Unicode maparik; pdftotext-ek zenbakiak "ТяУ" (0,1) eta "ТяФ" (0,2)
gisa ematen ditu eta testua irakurtezina da. Horregatik:
  - zenbakiak: pdftotext -bbox-en posizioak (zehatzak) → zutabea eta errenkada;
  - zutabeak: orria 300 dpi-ra marraztuta, taularen lerro bertikalak (tresnak/vrules.swift) eta zutabe-ordena finkoa
    (COLS192 / COLS112, orrietako goiburuetatik eskuz egiaztatua);
  - errenkadak: lerro horizontalak gradu-zutabean (tresnak/rules.swift);
  - gradu-izenak: macOS Vision OCR (tresnak/ocr.swift); OCR akatsak `FIX`-en.
Orri-jauziak zatitutako errenkadak (zenbakirik gabeko jarraipena) aurrekoari lotzen zaizkio.
Egiaztapena: 2.840 + 147 zenbaki; laginak orriaren irudiarekin alderatuta (2026-12-03).
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tresnak')
DOCS = [  # (gakoa, pdf, orriak, zutabeak)
    ('2025', 'ponderaciones_2027-28_BOJA192-2025.pdf', range(3, 13), 'COLS192'),
    ('2026', 'ponderaciones_complementarias_BOJA112-2026.pdf', [4], 'COLS112'),
]
COLS192 = ['musika_analisia', 'arte_eszenikoak', 'biologia', 'zientzia_orokorrak', 'korua', 'marrazketa_artistikoa',
           'marrazketa_teknikoa_ap', 'marrazketa_teknikoa', 'diseinua', 'enpresa', 'fisika', 'oinarri_artistikoak',
           'geografia', 'geologia', 'greziera', 'musika_historia', 'artearen_historia', 'latina', 'literatura_dramatikoa',
           'mate_gz', 'matematika', 'mugimenduak', 'kimika', 'teknika_grafikoak', 'teknologia', 'atzerri2']
# 2026ko akordioan "Segunda Lengua Extranjera II" Técnicas eta Tecnología baino lehen dago
COLS112 = COLS192[:23] + ['atzerri2', 'teknika_grafikoak', 'teknologia']
VAL = {'ТяУ': 0.1, 'ТяФ': 0.2}
# OCR akatsak eta "+" galduak (izen ofizialak orriaren iruditik)
FIX = {
    'Ingenieria Intormática. Ingeniería del Software': 'Ingeniería Informática. Ingeniería del Software',
    'Ingenieria Civil + y Dirección de Administración Empresas': 'Ingeniería Civil + Administración y Dirección de Empresas',
    'Grado en Arqueología † Historia': 'Grado en Arqueología + Historia',
    'Grado en Arqueologia Historia': 'Grado en Arqueología + Historia',
    'Grado en Marketing Comunicación Digital': 'Grado en Marketing y Comunicación Digital',
    'Grado en Derecho Finanzas, Contabilidad y Auditoría': 'Grado en Derecho + Finanzas, Contabilidad y Auditoría',
    'Turismo Administración y Dirección de Empresas': 'Turismo + Administración y Dirección de Empresas',
    'Grado en Industrias Español y sus Culturas': 'Grado en Industrias del Español y sus Culturas',
}


def tool(name):
    exe = os.path.join(tempfile.gettempdir(), 'andalucia_' + name)
    src = os.path.join(TOOLS, name + '.swift')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(['swiftc', '-O', src, '-o', exe], check=True)
    return exe


def collapse(xs):
    out = []
    for x in xs:
        if out and x - out[-1][-1] <= 3:
            out[-1].append(x)
        else:
            out.append([x])
    return [sum(g) / len(g) for g in out]


def ints(cmd):
    return [int(x) for x in subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split()]


def page(pdf, p, cols, tmp):
    png = os.path.join(tmp, f'p{p}')
    subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '300', '-singlefile', '-png', pdf, png], check=True)
    png += '.png'
    W = []
    for line in subprocess.run([tool('ocr'), png], capture_output=True, text=True, check=True).stdout.splitlines():
        b, t = line.split('\t')
        x0, y0, x1, y1 = map(float, b.split())
        W.append(dict(x0=x0, y0=y0, x1=x1, y1=y1, t=t, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2))
    g = sorted([w for w in W if w['t'] == 'Grado' and w['x0'] < 400], key=lambda w: w['y0'])[0]  # goiburuko "Grado"
    gy = g['y1']
    vx = collapse(ints([tool('vrules'), png, str(int(gy - 250)), str(int(gy - 20))]))
    if vx[0] > g['x0']:
        vx = [g['x0'] - 4] + vx
    assert len(vx) == len(cols) + 3, (pdf, p, len(vx))
    lab, ram = (vx[0], vx[1]), (vx[1], vx[2])
    hy = [y for y in collapse(ints([tool('rules'), png, str(int(vx[0] + 6)), str(int(vx[1] - 6))])) if gy - 8 < y < 3200]
    rows = [dict(y0=a, y1=b, name=[], rama=[], w={}) for a, b in zip(hy, hy[1:])]

    def row(cy):
        r = [r for r in rows if r['y0'] < cy < r['y1']]
        return r[0] if r else None
    for w in W:
        r = row(w['cy'])
        if r and lab[0] < w['cx'] < lab[1]:
            r['name'].append(w)
        elif r and ram[0] < w['cx'] < ram[1]:
            r['rama'].append(w)
    out = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    n = 0
    for a, b, c, d, t in re.findall(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">([^<]*)</word>', out):
        if not re.fullmatch(r'(Тя.\x01?)+', t):  # zenbakiak bakarrik (oin-oharreko testua ez)
            continue
        a, c = float(a), float(c)
        cw = (c - a) / len(t)
        for m in re.finditer(r'Тя.', t):  # hitz batean zenbaki bat baino gehiago egon daitezke
            cx, cy = (a + cw * (m.start() + 1.5)) * 300 / 72, (float(b) + float(d)) / 2 * 300 / 72
            r = row(cy)
            ci = [i for i in range(len(cols)) if vx[i + 2] < cx < vx[i + 3]]
            assert r and len(ci) == 1 and m.group(0) in VAL, (pdf, p, t, cx, cy)
            assert cols[ci[0]] not in r['w']
            r['w'][cols[ci[0]]] = VAL[m.group(0)]
            n += 1
    res = []
    for r in rows:
        lines = []
        for w in sorted(r['name'], key=lambda w: w['cy']):
            if lines and abs(w['cy'] - lines[-1][-1]['cy']) < 15:
                lines[-1].append(w)
            else:
                lines.append([w])
        name = ' '.join(' '.join(w['t'] for w in sorted(l, key=lambda w: w['x0'])) for l in lines)
        rama = ''.join(w['t'] for w in sorted(r['rama'], key=lambda w: w['cy']))
        res.append(dict(name=' '.join(name.split()), rama=rama, w=dict(sorted(r['w'].items())), page=p))
    return res, n


def main():
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for key, f, pages, cols in DOCS:
            R, N = [], 0
            for p in pages:
                res, n = page(os.path.join(HERE, 'pdf', f), p, globals()[cols], tmp)
                for r in res:
                    if not r['w'] and R:  # orri-jauzian zatitutako errenkada
                        R[-1]['name'] += ' ' + r['name']
                    else:
                        R.append(r)
                N += n
            for r in R:
                r['name'] = FIX.get(r['name'], r['name'])
                r['doc'] = key
            print(f, len(R), 'errenkada,', N, 'zenbaki', file=sys.stderr)
            out += R
    json.dump(out, open(os.path.join(HERE, 'haztapenak.json'), 'w'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
