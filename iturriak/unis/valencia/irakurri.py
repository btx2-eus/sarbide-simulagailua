#!/usr/bin/env python3
"""Valentziako unibertsitate publikoen ebaki-notak (GVA, "Notas de Corte por Titulaciones y Cupos").

PDFak testu-geruzarekin daude. `pdftotext -bbox` erabiltzen da: tituluaren zutabea (x < 320)
eta "General" zutabea (zenbakiaren eskuin-ertza 465-501 artean, ondoren "(Jun.)" edo "(Jul.)").
Titulu-lerro bakoitza bertikalki hurbilen duen "General" balioari esleitzen zaio.

Irteera: ebakiak.json  {urtea: {kodea: {"n": izena, "u": uni, "z": zentroa, "c": nota, "k": "Jun"|"Jul"}}}
"""
import html, json, os, re, subprocess, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, 'pdf')
FILES = {   # urtea → PDFa (ikus README: zein adjudikazio)
    2022: 'notas2022.pdf',
    2023: 'notas2023.pdf',
    2024: 'notas2024.pdf',
    2025: 'notas2025_1_11jul.pdf',
    2026: 'notas2026_1_10jul.pdf',
}
UNIS = [('ALACANT', 'UA'), ('ALICANTE', 'UA'), ('JAUME I', 'UJI'), ('MIGUEL HERN', 'UMH'),
        ('POLITÈCNICA', 'UPV'), ('POLITECNICA', 'UPV'), ('ESTUDI GENERAL', 'UV')]
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
NUM = re.compile(r'^\d{1,2}(,\d{1,3})?$')
TITLE = re.compile(r'^(.*?)(?:\s+por\s+la\s+Universi[^,]*)?\s*,\s*(\d{3,5})\s*\((.*)\)\s*$')


def pages(path):
    out = subprocess.run(['pdftotext', '-bbox', path, '-'], capture_output=True, text=True, check=True).stdout
    for chunk in out.split('<page ')[1:]:
        yield [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(chunk)]


def read(path):
    res, uni = {}, None
    for words in pages(path):
        text = ' '.join(w[4] for w in words)
        up = text.upper()
        if 'Notas de Corte por Titulaciones' not in text or 'Título' not in text:
            continue
        head = ' '.join(w[4] for w in words if w[1] < 80).upper()
        for k, v in UNIS:
            if k in head:
                uni = v
                break
        top = min(w[1] for w in words if w[4] == 'Título') + 12
        foot = min([w[1] for w in words if (w[4] == 'Convocatoria' or re.match(r'^\d\d/\d\d/\d{4}$', w[4])) and w[1] > top] or [800]) - 2
        G = [w for w in words if w[4] == 'General' and w[1] < top][0]   # goiburukoa, ez "(Estudi General)"
        gen = []   # (y, value, convocatoria)
        for i, w in enumerate(words):
            if not (top <= w[1] < foot) or not NUM.match(w[4]) or not (G[0] - 12 <= w[2] <= G[2] + 22):
                continue
            nxt = [v for v in words if abs(v[1] - w[1]) < 1 and 0 <= v[0] - w[2] <= 4 and v[4] in ('(Jun.)', '(Jul.)')]
            k = nxt[0][4].strip('().') if nxt else ''
            gen.append((w[1], float(w[4].replace(',', '.')), k))
        lines = defaultdict(list)
        for w in words:
            if top <= w[1] < foot and w[0] < 320 and not (NUM.match(w[4]) and w[0] > 250):
                lines[round(w[1], 0)].append(w)
        if lines and not gen:
            sys.exit(f'{path}: orri batean titulurik bai baina notarik ez')
        groups = defaultdict(list)
        for y in sorted(lines):
            g = min(range(len(gen)), key=lambda i: abs(gen[i][0] - y))
            groups[g].append(' '.join(w[4] for w in sorted(lines[y], key=lambda w: w[0])))
        for g, parts in groups.items():
            t = re.sub(r'\s+', ' ', ' '.join(parts)).strip()
            m = TITLE.match(t)
            if not m:
                sys.exit(f'{path}: ezin da irakurri: {t!r}')
            name, code, centre = m.group(1).strip(), m.group(2), m.group(3).strip()
            if code in res:
                sys.exit(f'{path}: kode bikoiztua {code}')
            res[code] = {'n': name, 'u': uni, 'z': centre, 'c': gen[g][1], 'k': gen[g][2]}
        if len(groups) != len(gen):
            sys.exit(f'{path}: {len(gen)} nota baina {len(groups)} titulu orri batean')
    return res


if __name__ == '__main__':
    files = dict(FILES)
    if len(sys.argv) > 1:   # proba: python3 irakurri.py fitxategia.pdf
        r = read(sys.argv[1])
        print(len(r), 'gradu'); sys.exit()
    out = {}
    for y, f in files.items():
        out[str(y)] = read(os.path.join(PDF, f))
        ks = defaultdict(int)
        for v in out[str(y)].values():
            ks[v['k']] += 1
        print(y, f, len(out[str(y)]), 'gradu', dict(ks), dict(sorted(defaultdict(int, {u: sum(1 for v in out[str(y)].values() if v['u'] == u) for u in 'UA UJI UMH UPV UV'.split()}).items())))
    # 2026ko azken adjudikazioa (urriak 1), informazio gisa bakarrik (oharra txartelean)
    out['2026_azkena'] = read(os.path.join(PDF, 'notas2026_8_1oct.pdf'))
    print('2026_azkena notas2026_8_1oct.pdf', len(out['2026_azkena']), 'gradu')
    json.dump(out, open(os.path.join(HERE, 'ebakiak.json'), 'w'), ensure_ascii=False, indent=0, sort_keys=True)
