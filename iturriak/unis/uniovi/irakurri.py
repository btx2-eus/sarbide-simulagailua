#!/usr/bin/env python3
"""Uniovi: "Díptico Oferta Académica · Notas de Corte" (urtero, 2 orri, bi zutabe orriko) → ebakiak.json.

Erabilera: python3 irakurri.py

Gradu bakoitzeko errenkada: izena · prezioa (€) · herria · Junio (Ordinaria) · Julio (Extraord.).
pdftotext -bbox: errenkadaren aingura = prezioaren zenbakia (adib. 771,12); balioak aingurarekin lerrokatuta eta "Junio"/"Julio"
goiburuen x-aren inguruan. PDFetan testu bertikal ezkutu bat dago Julio zutabearen ondoan (zifra solteak,
altuera 8,0 eta ez 7,5): altueragatik eta lerrokatzeagatik baztertzen da.
"""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {'2023': 'notas_2023-24.pdf', '2024': 'notas_2024-25.pdf', '2025': 'notas_2025-26.pdf', '2026': 'notas_2026-27.pdf'}
NUM = re.compile(r'^(\d{1,2}(,\d{1,3})?|—|-+)$')


def words(pdf, page):
    out = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True, text=True).stdout
    return [dict(x0=float(a), y0=float(b), x1=float(c), y1=float(d), t=html.unescape(t))
            for a, b, c, d, t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', out)]


def val(ts):
    s = ''.join(ts).strip()
    if not s or set(s) <= set('—-'):
        return None
    return float(s.replace(',', '.'))


def parse(pdf):
    rows = []
    info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    n = int(re.search(r'Pages:\s+(\d+)', info).group(1))
    pw = float(re.search(r'Page size:\s+([\d.]+)', info).group(1))
    for page in range(1, n + 1):
        W = words(pdf, page)
        heads = {k: sorted([w for w in W if w['t'] == k], key=lambda w: w['x0']) for k in ('Junio', 'Julio')}
        if len(heads['Junio']) != 2:
            continue
        mid = pw / 2  # bi zutabeen arteko muga: orriaren erdia
        for half in (0, 1):
            jx = (heads['Junio'][half]['x0'] + heads['Junio'][half]['x1']) / 2
            lx = (heads['Julio'][half]['x0'] + heads['Julio'][half]['x1']) / 2
            hy = heads['Junio'][half]['y1']
            inh = lambda w: (w['x0'] < mid) == (half == 0)
            anchors = sorted([w for w in W if re.fullmatch(r'\d{3},\d\d', w['t']) and inh(w) and w['y0'] > hy], key=lambda w: w['y0'])
            if not anchors:
                continue
            # prezioaren zenbakia € aurrean; izenaren zutabea haren ezkerrean
            px = min(w['x0'] for w in W if inh(w) and re.fullmatch(r'\d{3},\d\d', w['t']) and w['y0'] > hy)
            # izenen hasiera: hitz luzeen x0 ohikoena (adar-etiketa bertikalak ezkerrean geratzen dira)
            xs = [round(w['x0']) for w in W if inh(w) and w['y0'] > hy and w['x1'] < px and len(w['t']) >= 4 and w['x1'] - w['x0'] > w['y1'] - w['y0']]
            nx0 = max(set(xs), key=xs.count)
            fh = anchors[0]['y1'] - anchors[0]['y0']   # letra-tamaina; adar-etiketa bertikalak handiagoak dira
            namew = [w for w in W if inh(w) and nx0 - 1 <= w['x0'] and w['x1'] < px - 2 and w['y0'] > hy and 0.55 * fh < w['y1'] - w['y0'] < fh + 0.6]
            lines = {}
            for w in namew:
                k = round(w['y0'] * 2) / 2
                lines.setdefault(k, []).append(w)
            # each name line goes to the nearest anchor row
            groups = {i: [] for i in range(len(anchors))}
            for y, ws in sorted(lines.items()):
                cy = y + 3.7
                i = min(range(len(anchors)), key=lambda i: abs(anchors[i]['y0'] + 3.7 - cy))
                if abs(anchors[i]['y0'] + 3.7 - cy) < 14:
                    groups[i].append((y, ' '.join(w['t'] for w in sorted(ws, key=lambda w: w['x0']))))
            for i, a in enumerate(anchors):
                ay, ah = a['y0'], a['y1'] - a['y0']
                cell = lambda cx: [w['t'] for w in sorted(W, key=lambda w: w['x0'])
                                   if abs((w['x0'] + w['x1']) / 2 - cx) < 16 and abs(w['y0'] - ay) < 1.6
                                   and abs((w['y1'] - w['y0']) - ah) < 0.3 and NUM.match(w['t'])]
                town = [w['t'] for w in W if inh(w) and abs(w['y0'] - ay) < 1.6 and a['x1'] + 8 < w['x0'] < jx - 14]
                name = re.sub(r'\s+', ' ', ' '.join(t for _, t in sorted(groups[i]))).strip()
                rows.append({'n': name, 'town': ' '.join(town), 'jun': val(cell(jx)), 'jul': val(cell(lx)),
                             'raw': (cell(jx), cell(lx)), 'page': page, 'half': half})
    return rows


def main():
    out = {}
    for y, f in FILES.items():
        R = parse(os.path.join(HERE, 'pdf', f))
        # 2023: (5) "Prevista su implantación para el curso 2024/2025" → baliorik gabe (CAFD, Criminología)
        bad = [r for r in R if (r['jun'] is None and not r['n'].startswith('(5)')) or not r['n'] or not r['town']]
        for r in bad:
            print('  ??', y, r, file=sys.stderr)
        out[y] = [{k: r[k] for k in ('n', 'town', 'jun', 'jul')} for r in R if r['jun'] is not None]
        print(y, len(R), 'errenkada')
    json.dump(out, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
